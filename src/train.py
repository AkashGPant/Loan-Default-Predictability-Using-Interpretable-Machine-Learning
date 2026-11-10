"""Offline training, model selection, threshold freezing, and final-test evaluation.

Order of operations (the final test set is touched only in step 5):
 1. Shared 3-fold CV on model development with a bounded random search per model (AP scoring).
 2. Class-weighting ablation (reported only; the protocol trains unweighted models).
 3. Refit best configs on model development; score them on policy validation.
 4. Select model (best policy-validation AP) and threshold (max F1 on policy validation); save bundle.
 5. Evaluate every frozen model on the untouched final test set.

Run:  python -m src.train
"""
import json
import platform
import time
from datetime import datetime, timezone
from importlib.metadata import version

import joblib
import numpy as np
import pandas as pd
from scipy.stats import loguniform
from sklearn.base import clone
from sklearn.calibration import calibration_curve
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (average_precision_score, balanced_accuracy_score, brier_score_loss,
                             confusion_matrix, f1_score, precision_recall_curve, precision_score,
                             recall_score, roc_auc_score, roc_curve)
from sklearn.model_selection import PredefinedSplit, RandomizedSearchCV, cross_val_predict, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeClassifier, export_text
from xgboost import XGBClassifier

from src import config as C
from src.data import load_splits, sha256

PACKAGES = ["numpy", "pandas", "scikit-learn", "xgboost", "shap", "lime", "streamlit", "plotly", "matplotlib"]


def make_preprocessor(scale):
    """Numeric columns scaled only for logistic regression; recorded categories one-hot encoded."""
    return ColumnTransformer(
        [("num", StandardScaler() if scale else "passthrough", C.NUMERIC),
         ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), C.CATEGORICAL)],
        verbose_feature_names_out=False)


# name -> (estimator, scale numerics?, search space, n_iter). Budget kept small on purpose.
CANDIDATES = {
    "Dummy (prior)": (DummyClassifier(strategy="prior"), False, None, 0),
    "Logistic Regression": (LogisticRegression(max_iter=3000), True,
                            {"model__C": loguniform(1e-3, 10)}, 6),
    "Decision Tree (shallow)": (DecisionTreeClassifier(random_state=C.SEED), False,
                                {"model__max_depth": [3, 4, 5], "model__min_samples_leaf": [50, 100, 200, 400],
                                 "model__ccp_alpha": [0.0, 1e-4, 5e-4]}, 8),
    "Random Forest": (RandomForestClassifier(random_state=C.SEED, n_jobs=-1), False,
                      {"model__n_estimators": [200, 300], "model__max_depth": [6, 8, 12],
                       "model__min_samples_leaf": [10, 25, 50], "model__max_features": ["sqrt", 0.5]}, 6),
    "XGBoost": (XGBClassifier(tree_method="hist", eval_metric="logloss", random_state=C.SEED, n_jobs=-1), False,
                {"model__n_estimators": [200, 400, 600], "model__max_depth": [2, 3, 4, 5],
                 "model__learning_rate": [0.03, 0.05, 0.1], "model__subsample": [0.7, 0.85, 1.0],
                 "model__colsample_bytree": [0.6, 0.8, 1.0], "model__min_child_weight": [1, 5, 10],
                 "model__reg_lambda": [1, 5, 10]}, 10),
}
SCORING = {"ap": "average_precision", "auc": "roc_auc", "brier": "neg_brier_score"}


def pipeline(name):
    est, scale, _, _ = CANDIDATES[name]
    return Pipeline([("prep", make_preprocessor(scale)), ("model", clone(est))])


def threshold_metrics(y, p, t):
    pred = (p >= t).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    return {"threshold": float(t), "precision": float(precision_score(y, pred, zero_division=0)),
            "recall": float(recall_score(y, pred)), "f1": float(f1_score(y, pred)),
            "balanced_accuracy": float(balanced_accuracy_score(y, pred)),
            "flag_rate": float(pred.mean()), "confusion": {"tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)}}


def prob_metrics(y, p):
    return {"n": int(len(y)), "defaults": int(y.sum()), "prevalence": float(y.mean()),
            "average_precision": float(average_precision_score(y, p)),
            "roc_auc": float(roc_auc_score(y, p)) if p.std() > 0 else 0.5,
            "brier": float(brier_score_loss(y, p)), "ece": expected_calibration_error(y, p)}


def expected_calibration_error(y, p, bins=10):
    edges = np.linspace(0, 1, bins + 1)
    idx = np.clip(np.digitize(p, edges[1:-1]), 0, bins - 1)
    return float(sum(abs(y[idx == b].mean() - p[idx == b].mean()) * (idx == b).mean()
                     for b in range(bins) if (idx == b).any()))


def curves(y, p):
    fpr, tpr, _ = roc_curve(y, p)
    prec, rec, _ = precision_recall_curve(y, p)
    frac, mean_pred = calibration_curve(y, p, n_bins=10, strategy="uniform")
    counts = np.histogram(p, bins=np.linspace(0, 1, 11))[0]
    step = max(1, len(fpr) // 300)  # thin long curves for storage
    return {"roc": {"fpr": fpr[::step].tolist() + [1.0], "tpr": tpr[::step].tolist() + [1.0]},
            "pr": {"recall": rec[::max(1, len(rec) // 300)].tolist(), "precision": prec[::max(1, len(prec) // 300)].tolist()},
            "calibration": {"mean_predicted": mean_pred.tolist(), "observed": frac.tolist(),
                            "bin_counts": [int(c) for c in counts if c > 0]}}


def f1_threshold(y, p):
    """Max default-class F1 on policy validation; ties broken toward the higher threshold."""
    prec, rec, thr = precision_recall_curve(y, p)
    f1 = 2 * prec[:-1] * rec[:-1] / np.clip(prec[:-1] + rec[:-1], 1e-12, None)
    best = np.flatnonzero(np.isclose(f1, f1.max()))[-1]
    return float(thr[best])


def recall_threshold(y, p, target=0.70):
    prec, rec, thr = precision_recall_curve(y, p)
    ok = np.flatnonzero(rec[:-1] >= target)
    return float(thr[ok[-1]])


def build_schema(X):
    schema = {}
    for c in C.FEATURES:
        desc, unit = C.DESCRIPTIONS[c]
        s = X[c]
        entry = {"description": desc, "unit": unit, "min": int(s.min()), "max": int(s.max()),
                 "p01": float(s.quantile(0.01)), "p99": float(s.quantile(0.99)), "median": float(s.median())}
        if c in C.CATEGORICAL:
            entry.update(kind="categorical", allowed=sorted(int(v) for v in s.unique()),
                         labels={str(k): v for k, v in C.CATEGORY_LABELS[c].items()})
        elif c in C.PAY_STATUS:
            entry.update(kind="ordinal", allowed=list(range(-2, 10)))
        else:
            entry.update(kind="numeric")
        schema[c] = entry
    return schema


def interpretable_summaries(fitted):
    lr = fitted["Logistic Regression"]
    names = lr["prep"].get_feature_names_out()
    coefs = pd.DataFrame({"column": names, "coefficient_per_sd_or_indicator": lr["model"].coef_[0]})
    coefs["original_feature"] = [n.rsplit("_", 1)[0] if n.split("_")[0] in C.CATEGORICAL else n for n in names]
    coefs["description"] = coefs.original_feature.map(lambda f: C.DESCRIPTIONS[f][0])
    coefs = coefs.reindex(coefs.coefficient_per_sd_or_indicator.abs().sort_values(ascending=False).index)
    tree = fitted["Decision Tree (shallow)"]
    rules = export_text(tree["model"], feature_names=list(tree["prep"].get_feature_names_out()),
                        show_weights=True, decimals=0)
    return {"logistic_intercept": float(lr["model"].intercept_[0]),
            "logistic_coefficients": coefs.to_dict("records"),
            "logistic_note": ("Coefficients are log-odds changes per one standard deviation of a numeric input "
                              "(training-fold scaling) or for a category indicator, holding other inputs fixed. "
                              "Associations only; collinear history variables share weight."),
            "tree_rules": rules,
            "tree_note": "Leaf weights are training-sample class counts [no default, default]."}


def bootstrap_ap_diff(y, p_a, p_b, n=1000):
    rng = np.random.default_rng(C.SEED)
    diffs = []
    for _ in range(n):
        i = rng.integers(0, len(y), len(y))
        if y[i].min() == y[i].max():
            continue
        diffs.append(average_precision_score(y[i], p_a[i]) - average_precision_score(y[i], p_b[i]))
    return {"mean_diff": float(np.mean(diffs)), "ci95": [float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))],
            "resamples": len(diffs)}


def subgroup_audit(df, p, t):
    rows = []
    groups = {"SEX": df[C.SENSITIVE].map({1: "male (1)", 2: "female (2)"}),
              "AGE band": pd.cut(df.AGE, [0, 29, 39, 49, 200], labels=["21-29", "30-39", "40-49", "50+"]).astype(str)}
    y = df[C.TARGET].to_numpy()
    for gname, g in groups.items():
        for val in sorted(g.unique()):
            m = (g == val).to_numpy()
            yy, pp = y[m], p[m]
            pred = pp >= t
            pos, neg = int(yy.sum()), int((1 - yy).sum())
            ok = pos >= 30 and neg >= 30
            rows.append({"group": gname, "value": val, "n": int(m.sum()), "defaults": pos, "non_defaults": neg,
                         "prevalence": float(yy.mean()), "mean_predicted": float(pp.mean()),
                         "flag_rate": float(pred.mean()),
                         "tpr": float(pred[yy == 1].mean()) if ok else None,
                         "fpr": float(pred[yy == 0].mean()) if ok else None,
                         "precision": float(yy[pred].mean()) if ok and pred.any() else None,
                         "brier": float(brier_score_loss(yy, pp)), "supported": ok})
    return rows


def main():
    t_start = time.perf_counter()
    df = load_splits()
    part = {s: df[df.split == s].reset_index(drop=True) for s in ["model_dev", "policy_val", "final_test"]}
    Xd, yd = part["model_dev"][C.FEATURES], part["model_dev"][C.TARGET].to_numpy()
    Xv, yv = part["policy_val"][C.FEATURES], part["policy_val"][C.TARGET].to_numpy()
    Xt, yt = part["final_test"][C.FEATURES], part["final_test"][C.TARGET].to_numpy()
    cv = PredefinedSplit(part["model_dev"]["cv_fold"].to_numpy())
    C.RESULTS_DIR.mkdir(exist_ok=True)
    C.RELEASE_DIR.mkdir(parents=True, exist_ok=True)

    # 1. CV tuning on model development only
    fitted, dev_rows, cv_tables = {}, [], []
    for name, (_, _, space, n_iter) in CANDIDATES.items():
        t0 = time.perf_counter()
        if space is None:
            res = cross_validate(pipeline(name), Xd, yd, cv=cv, scoring=SCORING)
            best_params, scores = {}, {k: res[f"test_{k}"] for k in SCORING}
            model = pipeline(name).fit(Xd, yd)
            fits = 3
        else:
            search = RandomizedSearchCV(pipeline(name), space, n_iter=n_iter, scoring=SCORING, refit="ap", cv=cv,
                                        random_state=C.SEED, n_jobs=1)
            search.fit(Xd, yd)
            r, b = search.cv_results_, search.best_index_
            best_params = {k.replace("model__", ""): (v.item() if hasattr(v, "item") else v)
                           for k, v in search.best_params_.items()}
            scores = {k: np.array([r[f"split{i}_test_{k}"][b] for i in range(3)]) for k in SCORING}
            model, fits = search.best_estimator_, n_iter * 3 + 1
            tbl = pd.DataFrame(r)[["params", "mean_test_ap", "std_test_ap", "mean_test_auc", "mean_test_brier", "mean_fit_time"]]
            tbl.insert(0, "model", name)
            cv_tables.append(tbl)
        secs = time.perf_counter() - t0
        fitted[name] = model
        dev_rows.append({"model": name, "configs_tried": max(n_iter, 1), "fits": fits, "runtime_s": round(secs, 2),
                         "cv_ap_mean": scores["ap"].mean(), "cv_ap_sd": scores["ap"].std(),
                         "cv_auc_mean": scores["auc"].mean(), "cv_auc_sd": scores["auc"].std(),
                         "cv_brier_mean": -scores["brier"].mean(), "best_params": json.dumps(best_params)})
        print(f"{name:26s} CV AP {scores['ap'].mean():.4f}  AUC {scores['auc'].mean():.4f}  ({secs:.1f}s)")
    pd.DataFrame(dev_rows).to_csv(C.RESULTS_DIR / "dev_cv_results.csv", index=False)
    pd.concat(cv_tables).to_csv(C.RESULTS_DIR / "dev_search_all_configs.csv", index=False)

    # 2. Class-weight ablation (same folds, best configs); not used for selection
    ablation = []
    for name in ["Logistic Regression", "Decision Tree (shallow)", "Random Forest", "XGBoost"]:
        weighted = clone(fitted[name])
        if name == "XGBoost":
            weighted.set_params(model__scale_pos_weight=float((yd == 0).sum() / yd.sum()))
        else:
            weighted.set_params(model__class_weight="balanced")
        res = cross_validate(weighted, Xd, yd, cv=cv, scoring=SCORING)
        ablation.append({"model": name, "weighting": "balanced / scale_pos_weight",
                         "cv_ap_mean": res["test_ap"].mean(), "cv_auc_mean": res["test_auc"].mean(),
                         "cv_brier_mean": -res["test_brier"].mean(),
                         "unweighted_cv_ap_mean": next(r["cv_ap_mean"] for r in dev_rows if r["model"] == name),
                         "unweighted_cv_brier_mean": next(r["cv_brier_mean"] for r in dev_rows if r["model"] == name)})
    pd.DataFrame(ablation).to_csv(C.RESULTS_DIR / "dev_class_weight_ablation.csv", index=False)

    # 3-4. Policy validation: select model and threshold, assess calibration
    val = {name: m.predict_proba(Xv)[:, 1] for name, m in fitted.items()}
    learned = [n for n in fitted if n != "Dummy (prior)"]
    selected = max(learned, key=lambda n: average_precision_score(yv, val[n]))
    thresholds = {n: f1_threshold(yv, val[n]) for n in learned}
    thresholds["Dummy (prior)"] = 0.5
    thr = thresholds[selected]
    thr70 = recall_threshold(yv, val[selected])
    val_rows = [{"model": n, **prob_metrics(yv, val[n]),
                 **{f"at_0.5_{k}": v for k, v in threshold_metrics(yv, val[n], 0.5).items()},
                 **{f"at_selected_{k}": v for k, v in threshold_metrics(yv, val[n], thresholds[n]).items()}}
                for n in fitted]
    pd.json_normalize(val_rows).to_csv(C.RESULTS_DIR / "policy_val_results.csv", index=False)

    # Calibration assessment: Platt scaling fitted on out-of-fold model-development predictions (reported only).
    oof = cross_val_predict(clone(fitted[selected]), Xd, yd, cv=cv,
                            method="predict_proba")[:, 1]
    logit = lambda q: np.log(np.clip(q, 1e-6, 1 - 1e-6) / (1 - np.clip(q, 1e-6, 1 - 1e-6)))
    platt = LogisticRegression().fit(logit(oof).reshape(-1, 1), yd)
    val_platt = platt.predict_proba(logit(val[selected]).reshape(-1, 1))[:, 1]
    calibration = {"selected_model": selected,
                   "uncalibrated_val_brier": float(brier_score_loss(yv, val[selected])),
                   "platt_val_brier": float(brier_score_loss(yv, val_platt)),
                   "uncalibrated_val_ece": expected_calibration_error(yv, val[selected]),
                   "platt_val_ece": expected_calibration_error(yv, val_platt),
                   "decision": ("No calibration transformation is shipped (decided before final testing). Models are "
                                "trained unweighted, so their scores already target the observed default rate; the "
                                "Platt comparison above quantifies what calibration would change. Shipping the raw "
                                "model output keeps TreeSHAP and LIME explaining exactly the probability shown in "
                                "the dashboard.")}

    # Background and example inputs (training-only reference data)
    rng = np.random.default_rng(C.SEED)
    bg_idx = rng.choice(len(Xd), 200, replace=False)
    schema = build_schema(Xd)
    meta = {
        "model_version": C.MODEL_VERSION, "selected_model": selected,
        "selected_params": json.loads(next(r["best_params"] for r in dev_rows if r["model"] == selected)),
        "selection_rule": "Highest policy-validation average precision among learned models",
        "threshold": thr, "threshold_rule": "Maximum default-class F1 on policy validation (ties -> higher threshold)",
        "recall70_threshold": thr70, "positive_class": 1, "classes": [int(c) for c in fitted[selected].classes_],
        "output": "Uncalibrated predict_proba[:, 1] of the fitted pipeline = estimated probability of default next month",
        "calibration": calibration, "features": C.FEATURES, "excluded": [C.ID_COL, C.TARGET, C.SENSITIVE],
        "seed": C.SEED, "cv": "3-fold stratified, stored in data/manifests/split_manifest.csv",
        "background_size": 200, "background_ids": part["model_dev"][C.ID_COL].iloc[bg_idx].tolist(),
        "dataset": {"citation": C.DATASET_CITATION, "license": C.DATASET_LICENSE, "xls_sha256": sha256(C.RAW_XLS),
                    "rows": {s: int(len(v)) for s, v in part.items()}},
        "packages": {p: version(p) for p in PACKAGES}, "python": platform.python_version(),
        "platform": platform.platform(), "processor": platform.processor(),
        "trained_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    bundle = {"pipeline": fitted[selected], "schema": schema, "meta": meta,
              "background": Xd.iloc[bg_idx].reset_index(drop=True),
              "lime_training": Xd.to_numpy()}
    joblib.dump(bundle, C.BUNDLE_PATH, compress=3)  # frozen before the final test is read below
    (C.RELEASE_DIR / "metadata.json").write_text(json.dumps(meta, indent=2))
    (C.RESULTS_DIR / "interpretable_models.json").write_text(json.dumps(interpretable_summaries(fitted), indent=2))
    print(f"Selected {selected}, threshold {thr:.4f}; bundle frozen at {C.BUNDLE_PATH.name}")

    # 5. Final test: evaluate all frozen models once
    test = {name: m.predict_proba(Xt)[:, 1] for name, m in fitted.items()}
    test_rows = [{"model": n, **prob_metrics(yt, test[n]),
                  **{f"at_0.5_{k}": v for k, v in threshold_metrics(yt, test[n], 0.5).items()},
                  **{f"at_selected_{k}": v for k, v in threshold_metrics(yt, test[n], thresholds[n]).items()}}
                 for n in fitted]
    pd.json_normalize(test_rows).to_csv(C.RESULTS_DIR / "final_test_results.csv", index=False)
    pd.DataFrame({C.ID_COL: part["final_test"][C.ID_COL], "y": yt, "probability": test[selected]}).to_csv(
        C.RESULTS_DIR / "final_test_predictions.csv", index=False)
    summary = {
        "selected_model": selected, "thresholds": thresholds,
        "curves": {"policy_val": {n: curves(yv, val[n]) for n in fitted},
                   "final_test": {n: curves(yt, test[n]) for n in fitted}},
        "policy_val": val_rows, "final_test": test_rows,
        "recall70_scenario": {"threshold": thr70, "policy_val": threshold_metrics(yv, val[selected], thr70),
                              "final_test": threshold_metrics(yt, test[selected], thr70)},
        "test_ap_diff_selected_minus_logistic": bootstrap_ap_diff(yt, test[selected], test["Logistic Regression"]),
        "subgroup_audit_final_test": subgroup_audit(part["final_test"], test[selected], thr),
        "dev_cv": dev_rows, "class_weight_ablation": ablation, "calibration": calibration,
        "total_runtime_s": round(time.perf_counter() - t_start, 1),
    }
    (C.RESULTS_DIR / "evaluation_summary.json").write_text(json.dumps(summary, indent=2, default=float))

    # De-identified example clients from the final test set, evenly spaced over the score range
    order = np.argsort(test[selected])
    pick = order[np.linspace(0, len(order) - 1, 24).round().astype(int)]
    ex = part["final_test"].iloc[pick][C.FEATURES].copy()
    ex.insert(0, "example", [f"Example {i + 1:02d}" for i in range(len(pick))])
    ex["actual_default"] = yt[pick]
    ex["offline_probability"] = test[selected][pick]
    ex.to_csv(C.RELEASE_DIR / "example_clients.csv", index=False)
    print(f"Done in {summary['total_runtime_s']}s. Final-test AP ({selected}): "
          f"{average_precision_score(yt, test[selected]):.4f}")


if __name__ == "__main__":
    main()
