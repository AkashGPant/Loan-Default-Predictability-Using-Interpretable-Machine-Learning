"""Explanation reliability PILOT (prototype scale, not a completed research benchmark).

Protocol (fixed before running):
- Cohort: 30 policy-validation clients, evenly spaced over the selected model's score range.
- LIME: 10 seeds x 2,000 perturbations per client; budget check with 5,000 on 10 of those clients.
- TreeSHAP control: the identical explainer configuration repeated 10 times (tests determinism only).
- SHAP reference sensitivity: 5 different 200-row training backgrounds (a separate question from seeds).
- Metric: top-k Jaccard overlap of features ranked by |attribution|, k = 3, 5 (primary), 10,
  averaged over all run pairs WITHIN each client first, then summarised across clients
  (bootstrap 95% CI over clients). Ties are broken by schema order.

Run:  python -m src.stability
"""
import itertools
import json
import platform
import time

import numpy as np
import pandas as pd

from src import config as C
from src.data import load_splits
from src.explain import lime_explain, make_shap_explainer, shap_explain
from src.inference import load_bundle, predict_proba

OUT = C.RESULTS_DIR / "stability"
COHORT, SEEDS, BIG_COHORT, BACKGROUNDS = 30, range(10), 10, range(5)
KS = (3, 5, 10)
NEAR_ZERO = 1e-3


def top_k(w, k):
    order = np.argsort(-np.abs(w), kind="stable")
    return frozenset(order[:k])


def mean_pairwise_jaccard(runs, k):
    sets = [top_k(w, k) for w in runs]
    return float(np.mean([len(a & b) / len(a | b) for a, b in itertools.combinations(sets, 2)]))


def sign_agreement(runs, k=5):
    """Share of run pairs whose shared top-k features have the same sign."""
    agree = []
    for a, b in itertools.combinations(runs, 2):
        shared = top_k(a, k) & top_k(b, k)
        agree += [np.sign(a[i]) == np.sign(b[i]) for i in shared]
    return float(np.mean(agree)) if agree else np.nan


def bootstrap_ci(x, n=1000):
    x = np.asarray(x)
    rng = np.random.default_rng(C.SEED)
    means = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(n)]
    return [float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))]


def main():
    bundle = load_bundle()
    df = load_splits()
    val = df[df.split == "policy_val"].reset_index(drop=True)
    p = predict_proba(bundle, val)
    pick = np.argsort(p)[np.linspace(0, len(p) - 1, COHORT).round().astype(int)]
    cohort = val.iloc[pick].reset_index(drop=True)
    rows = cohort[C.FEATURES].to_dict("records")
    OUT.mkdir(parents=True, exist_ok=True)
    per_client = [{"client": i, C.ID_COL: int(cohort[C.ID_COL][i]), "probability": float(p[pick][i]),
                   "actual_default": int(cohort[C.TARGET][i])} for i in range(COHORT)]

    # LIME, 2,000 perturbations x 10 seeds
    lime_runs, lime_log = {}, []
    for i, r in enumerate(rows):
        lime_runs[i] = []
        for s in SEEDS:
            out = lime_explain(bundle, r, seed=s, num_samples=2000)
            lime_runs[i].append(out["weights"])
            lime_log.append({"client": i, "seed": s, "num_samples": 2000, **{k: out[k] for k in
                             ["model_probability", "surrogate_probability", "abs_difference", "local_r2", "runtime_s"]}})
        print(f"LIME client {i + 1}/{COHORT}", end="\r")
    # LIME budget comparison, 5,000 perturbations on every third client
    big_clients = list(range(0, COHORT, COHORT // BIG_COHORT))[:BIG_COHORT]
    big_runs = {}
    for i in big_clients:
        big_runs[i] = []
        for s in SEEDS:
            out = lime_explain(bundle, rows[i], seed=s, num_samples=5000)
            big_runs[i].append(out["weights"])
            lime_log.append({"client": i, "seed": s, "num_samples": 5000, **{k: out[k] for k in
                             ["model_probability", "surrogate_probability", "abs_difference", "local_r2", "runtime_s"]}})
    lime_log = pd.DataFrame(lime_log)
    lime_log.to_csv(OUT / "lime_runs.csv", index=False)

    # TreeSHAP: identical configuration repeated (determinism control)
    explainer, units = make_shap_explainer(bundle)
    shap_runs, shap_times = {i: [] for i in range(COHORT)}, []
    for _ in SEEDS:
        for i, r in enumerate(rows):
            t0 = time.perf_counter()
            _, v = shap_explain(bundle, explainer, [r])
            shap_times.append(time.perf_counter() - t0)
            shap_runs[i].append(v[0])

    # SHAP reference sensitivity: 5 different training backgrounds of the same size
    dev = df[df.split == "model_dev"]
    bg_runs, bg_times = {i: [] for i in range(COHORT)}, []
    for b in BACKGROUNDS:
        bg = dev.sample(200, random_state=100 + b)[C.FEATURES]
        t0 = time.perf_counter()
        ex_b, _ = make_shap_explainer(bundle, background=bg)
        _, v = shap_explain(bundle, ex_b, rows)
        bg_times.append((time.perf_counter() - t0) / COHORT)
        for i in range(COHORT):
            bg_runs[i].append(v[i])

    for i, pc in enumerate(per_client):
        for k in KS:
            pc[f"lime2000_top{k}"] = mean_pairwise_jaccard(lime_runs[i], k)
            pc[f"treeshap_repeat_top{k}"] = mean_pairwise_jaccard(shap_runs[i], k)
            pc[f"shap_background_top{k}"] = mean_pairwise_jaccard(bg_runs[i], k)
            if i in big_runs:
                pc[f"lime5000_top{k}"] = mean_pairwise_jaccard(big_runs[i], k)
        pc["lime2000_sign_agreement_top5"] = sign_agreement(lime_runs[i])
        pc["shap_background_sign_agreement_top5"] = sign_agreement(bg_runs[i])
        pc["shap_background_max_abs_change"] = float(np.ptp(np.array(bg_runs[i]), axis=0).max())
        pc["lime_vs_shap_top5"] = len(top_k(lime_runs[i][0], 5) & top_k(shap_runs[i][0], 5)) / len(
            top_k(lime_runs[i][0], 5) | top_k(shap_runs[i][0], 5))
        pc["shap_near_zero_5th"] = bool(np.sort(np.abs(shap_runs[i][0]))[-5] < NEAR_ZERO)
    pcdf = pd.DataFrame(per_client)
    pcdf.to_csv(OUT / "per_client.csv", index=False)

    def summ(col, subset=None):
        x = pcdf.loc[subset, col] if subset is not None else pcdf[col]
        x = x.dropna()
        return {"mean": float(x.mean()), "median": float(x.median()), "min": float(x.min()),
                "ci95_over_clients": bootstrap_ci(x), "clients": int(len(x))}

    lt = lambda n: lime_log[lime_log.num_samples == n].runtime_s
    summary = {
        "label": "Prototype stability pilot (development cohort from policy validation); not a research benchmark",
        "model_version": bundle["meta"]["model_version"], "model": bundle["meta"]["selected_model"],
        "shap_units": units, "cohort": f"{COHORT} policy-validation clients evenly spaced over predicted score",
        "protocol": __doc__.strip().split("Protocol (fixed before running):")[1].split("Run:")[0].strip(),
        "top5_jaccard": {
            "lime_2000_x10_seeds": summ("lime2000_top5"),
            "lime_5000_x10_seeds": summ("lime5000_top5"),
            "lime_2000_same_clients_as_5000": summ("lime2000_top5", pcdf.client.isin(big_clients)),
            "treeshap_identical_config_x10": summ("treeshap_repeat_top5"),
            "shap_5_backgrounds": summ("shap_background_top5"),
            "lime_seed0_vs_treeshap": summ("lime_vs_shap_top5")},
        "top3_jaccard": {m: float(pcdf[f"{c}_top3"].mean()) for m, c in
                         [("lime_2000", "lime2000"), ("treeshap_repeat", "treeshap_repeat"), ("shap_background", "shap_background")]},
        "top10_jaccard": {m: float(pcdf[f"{c}_top10"].mean()) for m, c in
                          [("lime_2000", "lime2000"), ("treeshap_repeat", "treeshap_repeat"), ("shap_background", "shap_background")]},
        "sign_agreement_top5": {"lime_2000": float(pcdf.lime2000_sign_agreement_top5.mean()),
                                "shap_backgrounds": float(pcdf.shap_background_sign_agreement_top5.mean())},
        "shap_background_max_abs_change_median": float(pcdf.shap_background_max_abs_change.median()),
        "shap_clients_with_near_zero_5th_feature": int(pcdf.shap_near_zero_5th.sum()),
        "lime_fidelity": {str(n): {"median_abs_model_minus_surrogate": float(g.abs_difference.median()),
                                   "median_local_r2": float(g.local_r2.median())}
                          for n, g in lime_log.groupby("num_samples")},
        "runtime_s": {
            "lime_2000": {"median": float(lt(2000).median()), "p95": float(lt(2000).quantile(0.95)), "runs": int(len(lt(2000)))},
            "lime_5000": {"median": float(lt(5000).median()), "p95": float(lt(5000).quantile(0.95)), "runs": int(len(lt(5000)))},
            "treeshap_per_client": {"median": float(np.median(shap_times)), "p95": float(np.percentile(shap_times, 95)),
                                    "runs": len(shap_times), "note": "explainer built once; timings include the first (cold) call"},
            "shap_new_background_per_client": {"median": float(np.median(bg_times))},
        },
        "machine": {"processor": platform.processor(), "platform": platform.platform(), "python": platform.python_version()},
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary["top5_jaccard"], indent=2))
    print(json.dumps(summary["runtime_s"], indent=2))


if __name__ == "__main__":
    main()
