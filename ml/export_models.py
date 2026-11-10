"""Reconstitute the already frozen comparators; never tune using final-test results.
Run after src.train for a new experiment. Existing v1.0 research outputs remain intact.
"""
import json
from datetime import datetime, timezone
import joblib
import numpy as np
from src import config as C
from src.data import load_splits
from src.inference import load_bundle
from src.train import pipeline, prob_metrics

REGISTRY = C.RELEASE_DIR / "creditlens-v1.1.joblib"

def main():
    original = load_bundle()
    evidence = json.loads((C.RESULTS_DIR / "evaluation_summary.json").read_text())
    dev_results = evidence["dev_cv"]
    selected = max((r for r in dev_results if r["model"] != "Dummy (prior)"), key=lambda r: r["cv_ap_mean"])["model"]
    df = load_splits()
    dev, test = df[df.split == "model_dev"], df[df.split == "final_test"]
    models, checks = {}, {}
    for row in dev_results:
        name = row["model"]
        if name == original["meta"]["selected_model"]:
            fitted = original["pipeline"]
        else:
            fitted = pipeline(name).set_params(**{"model__"+k: v for k,v in json.loads(row["best_params"]).items()})
            fitted.fit(dev[C.FEATURES], dev[C.TARGET])
        # Verification of previously frozen models, not new performance selection.
        observed = prob_metrics(test[C.TARGET].to_numpy(), fitted.predict_proba(test[C.FEATURES])[:,1])
        saved = next(r for r in evidence["final_test"] if r["model"] == name)
        delta = max(abs(observed[k]-saved[k]) for k in ["average_precision","roc_auc","brier"])
        if delta > 1e-6:
            raise ValueError(f"{name}: reproduced metrics differ from frozen evidence: {delta}")
        checks[name] = delta
        models[name] = {**original, "pipeline": fitted, "meta": {**original["meta"],
            "model_version": "creditlens-v1.1", "selected_model": name,
            "threshold": evidence["thresholds"][name], "selected_params": json.loads(row["best_params"]),
            "selection_rule": "Highest stored development three-fold CV average precision",
            "artifact_origin": "Reconstituted frozen v1.0 comparator; no new tuning"}}
    release = {"models": models, "default_model": selected, "version": "creditlens-v1.1",
        "exported_utc": datetime.now(timezone.utc).isoformat(),
        "verification_max_metric_difference": checks,
        "selection_rule": "Highest stored development three-fold CV average precision",
        "research_note": "v1.0 selected Random Forest on policy validation. v1.1 defaults to XGBoost using stored development CV. Final-test evidence was already available before this interface migration; it is a reproduction, not a new untouched evaluation. Global explanations and stability pilot remain explicitly attributed to v1.0 Random Forest."}
    joblib.dump(release, REGISTRY, compress=3)
    (C.RELEASE_DIR / "creditlens-v1.1.json").write_text(json.dumps({k:v for k,v in release.items() if k!="models"}, indent=2))
    print(f"Exported {len(models)} frozen comparators; default: {selected}; checks: {checks}")

if __name__ == "__main__":
    main()

