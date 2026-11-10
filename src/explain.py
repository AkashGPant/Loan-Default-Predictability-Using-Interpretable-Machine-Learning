"""SHAP and LIME adapters for the frozen bundle, plus cached global analyses.

Every explanation explains the same output the dashboard shows:
predict_proba[:, 1] of the fitted pipeline (no calibration layer exists).

Run:  python -m src.explain     (precomputes global SHAP, permutation importance, PDP/ICE)
"""
import json
import time

import numpy as np
import pandas as pd
import shap
from lime.lime_tabular import LimeTabularExplainer
from sklearn.inspection import partial_dependence, permutation_importance
from sklearn.linear_model import LogisticRegression

from src import config as C
from src.inference import load_bundle, predict_proba, to_frame

GLOBAL_SAMPLE = 500
PDP_FEATURES = ["PAY_0", "LIMIT_BAL", "PAY_AMT1"]
LIME_SAMPLES = 2000
LIME_KERNEL_WIDTH = 0.75 * np.sqrt(len(C.FEATURES))  # LIME default, set explicitly so it is recorded


def groups_matrix(pipe):
    """0/1 matrix mapping each transformed column to its original feature (one-hot columns summed)."""
    names = pipe["prep"].get_feature_names_out()
    orig = [n.rsplit("_", 1)[0] if n.split("_")[0] in C.CATEGORICAL else n for n in names]
    M = np.zeros((len(names), len(C.FEATURES)))
    for i, o in enumerate(orig):
        M[i, C.FEATURES.index(o)] = 1
    return M


def make_shap_explainer(bundle, background=None):
    """TreeSHAP (interventional, probability output) for tree models; LinearExplainer (log-odds) for logistic."""
    pipe = bundle["pipeline"]
    bg = pipe["prep"].transform(to_frame(bundle["background"] if background is None else background))
    est = pipe["model"]
    if isinstance(est, LogisticRegression):
        return shap.LinearExplainer(est, bg), "log-odds"
    # explicit masker: shap otherwise silently subsamples the background to 100 rows
    masker = shap.maskers.Independent(bg, max_samples=len(bg))
    return shap.TreeExplainer(est, data=masker, feature_perturbation="interventional", model_output="probability"), "probability"


def explained_output(bundle, rows, units):
    """The exact quantity the SHAP values add up to."""
    if units == "probability":
        return predict_proba(bundle, rows)
    return bundle["pipeline"].decision_function(to_frame(rows))


def shap_explain(bundle, explainer, rows):
    """Return (base_values, attributions per original feature [n, 22]) for the positive class."""
    pipe = bundle["pipeline"]
    Z = pipe["prep"].transform(to_frame(rows))
    ex = explainer(Z)
    vals, base = np.asarray(ex.values), np.asarray(ex.base_values)
    if vals.ndim == 3:  # per-class output (e.g. sklearn forests): keep class 1 = default
        vals, base = vals[:, :, 1], base[:, 1]
    return np.broadcast_to(base, (len(Z),)).astype(float), vals @ groups_matrix(pipe)


def make_lime_explainer(bundle, seed):
    cat_idx = [C.FEATURES.index(c) for c in C.CATEGORICAL]
    names = {i: [C.CATEGORY_LABELS[c].get(k, str(k)) for k in range(max(C.CATEGORY_LABELS[c]) + 1)]
             for i, c in zip(cat_idx, C.CATEGORICAL)}
    return LimeTabularExplainer(bundle["lime_training"], feature_names=C.FEATURES,
                                class_names=["no default", "default"], categorical_features=cat_idx,
                                categorical_names=names, discretize_continuous=True, discretizer="quartile", kernel_width=LIME_KERNEL_WIDTH,
                                mode="classification", random_state=seed)


def lime_explain(bundle, row, seed=0, num_samples=LIME_SAMPLES):
    """LIME for the default class. Returns weights per original feature plus fidelity metadata."""
    pipe = bundle["pipeline"]
    pos = list(pipe.classes_).index(1)

    def predict_fn(A):  # same probability function the dashboard displays
        return pipe.predict_proba(pd.DataFrame(A, columns=C.FEATURES))

    t0 = time.perf_counter()
    lime_exp = make_lime_explainer(bundle, seed)
    x = to_frame([row]).to_numpy()[0].astype(float)
    exp = lime_exp.explain_instance(x, predict_fn, labels=(pos,), num_features=len(C.FEATURES), num_samples=num_samples)
    weights = np.zeros(len(C.FEATURES))
    for idx, w in exp.local_exp[pos]:
        weights[idx] = w
    model_p = float(exp.predict_proba[pos])
    surrogate = float(exp.local_pred[0])
    return {"weights": weights, "conditions": exp.as_list(label=pos), "model_probability": model_p,
            "surrogate_probability": surrogate, "abs_difference": abs(model_p - surrogate),
            "local_r2": float(exp.score), "intercept": float(exp.intercept[pos]),
            "seed": seed, "num_samples": num_samples, "kernel_width": float(LIME_KERNEL_WIDTH),
            "discretizer": "quartile", "runtime_s": time.perf_counter() - t0}


def main():
    from src.data import load_splits
    bundle = load_bundle()
    pipe, meta = bundle["pipeline"], bundle["meta"]
    df = load_splits()
    dev = df[(df.split == "model_dev") & ~df[C.ID_COL].isin(meta["background_ids"])]
    sample = dev.sample(GLOBAL_SAMPLE, random_state=C.SEED)
    C.EXPLAIN_DIR.mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    explainer, units = make_shap_explainer(bundle)
    base, vals = shap_explain(bundle, explainer, sample[C.FEATURES])
    shap_secs = time.perf_counter() - t0
    recon = np.abs(base + vals.sum(1) - explained_output(bundle, sample[C.FEATURES], units)).max()
    np.savez_compressed(C.EXPLAIN_DIR / "shap_global.npz", values=vals, base=base,
                        X=sample[C.FEATURES].to_numpy(), ids=sample[C.ID_COL].to_numpy())

    t0 = time.perf_counter()
    val = df[df.split == "policy_val"]
    perm = permutation_importance(pipe, val[C.FEATURES], val[C.TARGET], scoring="average_precision",
                                  n_repeats=10, random_state=C.SEED, n_jobs=1)
    perm_secs = time.perf_counter() - t0
    pd.DataFrame({"feature": C.FEATURES, "description": [C.DESCRIPTIONS[f][0] for f in C.FEATURES],
                  "ap_drop_mean": perm.importances_mean, "ap_drop_sd": perm.importances_std}) \
        .sort_values("ap_drop_mean", ascending=False).to_csv(C.EXPLAIN_DIR / "permutation_importance.csv", index=False)

    t0 = time.perf_counter()
    pdp_rows = dev.sample(400, random_state=C.SEED + 1)[C.FEATURES].astype(float)  # sklearn PDP rejects int columns
    pdp = {}
    for f in PDP_FEATURES:
        r = partial_dependence(pipe, pdp_rows, [f], kind="both", grid_resolution=25, percentiles=(0.02, 0.98))
        pdp[f] = {"grid": r["grid_values"][0].tolist(), "average": r["average"][0].tolist(),
                  "ice": r["individual"][0][:60].tolist(), "observed": pdp_rows[f].tolist()}
    pdp_secs = time.perf_counter() - t0
    (C.EXPLAIN_DIR / "pdp_ice.json").write_text(json.dumps(pdp))

    info = {"model_version": meta["model_version"], "model": meta["selected_model"], "shap_units": units,
            "shap_explainer": type(explainer).__name__, "shap_feature_perturbation": "interventional",
            "shap_sample": f"{GLOBAL_SAMPLE} model-development rows (seed {C.SEED}), excluding background rows",
            "background": f"{meta['background_size']} model-development rows (seed {C.SEED})",
            "shap_reconstruction_max_abs_error": float(recon), "shap_runtime_s": shap_secs,
            "permutation": "policy-validation set, average precision, 10 repeats", "permutation_runtime_s": perm_secs,
            "pdp_rows": "400 model-development rows; grid between 2nd and 98th percentile", "pdp_runtime_s": pdp_secs,
            "packages": {"shap": shap.__version__}}
    (C.EXPLAIN_DIR / "global_meta.json").write_text(json.dumps(info, indent=2))
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
