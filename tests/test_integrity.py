"""Focused integrity checks. Run after `python -m src.data` and `python -m src.train`:  pytest -q"""
import json

import numpy as np
import pandas as pd
import pytest

from src import config as C
from src.data import load_splits, sha256
from src.explain import (explained_output, groups_matrix, lime_explain, make_shap_explainer, shap_explain)
from src.inference import load_bundle, predict_proba, validate


@pytest.fixture(scope="module")
def bundle():
    return load_bundle()


@pytest.fixture(scope="module")
def splits():
    return load_splits()


def test_target_identifier_and_sex_excluded(bundle):
    used = list(bundle["pipeline"].feature_names_in_)
    for col in (C.ID_COL, C.TARGET, C.SENSITIVE, "default payment next month"):
        assert col not in used and col not in C.FEATURES
    assert used == C.FEATURES and len(used) == 22


def test_partitions_disjoint_and_complete(splits):
    groups = {s: set(splits.loc[splits.split == s, C.ID_COL]) for s in ["model_dev", "policy_val", "final_test"]}
    assert not (groups["model_dev"] & groups["policy_val"]) and not (groups["model_dev"] & groups["final_test"])
    assert not (groups["policy_val"] & groups["final_test"])
    assert sum(map(len, groups.values())) == len(splits) == 30000
    frac = {s: len(g) / 30000 for s, g in groups.items()}
    assert abs(frac["model_dev"] - 0.64) < 0.01 and abs(frac["policy_val"] - 0.16) < 0.01 and abs(frac["final_test"] - 0.20) < 0.01
    prev = splits.groupby("split")[C.TARGET].mean()
    assert prev.max() - prev.min() < 0.005  # stratified
    assert set(splits.loc[splits.split == "model_dev", "cv_fold"]) == {0, 1, 2}
    assert (splits.loc[splits.split != "model_dev", "cv_fold"] == -1).all()


def test_identical_feature_rows_share_a_partition(splits):
    cols = [c for c in splits.columns if c not in (C.ID_COL, C.TARGET, "split", "cv_fold")]
    dup = splits[splits.duplicated(cols, keep=False)]
    assert dup.groupby(cols)["split"].nunique().max() == 1
    assert dup.groupby(cols)["cv_fold"].nunique().max() == 1


def test_offline_and_dashboard_predictions_agree(bundle, splits):
    offline = pd.read_csv(C.RESULTS_DIR / "final_test_predictions.csv")
    test = splits[splits.split == "final_test"].set_index(C.ID_COL).loc[offline[C.ID_COL]]
    np.testing.assert_allclose(predict_proba(bundle, test), offline.probability, atol=1e-7)
    ex = pd.read_csv(C.RELEASE_DIR / "example_clients.csv")
    rows = ex[C.FEATURES].to_dict("records")  # the dashboard passes dicts like these
    np.testing.assert_allclose(predict_proba(bundle, rows), ex.offline_probability, atol=1e-7)


def test_class_and_feature_ordering(bundle, splits):
    pipe = bundle["pipeline"]
    assert list(pipe.classes_) == [0, 1] and bundle["meta"]["positive_class"] == 1
    rows = splits[C.FEATURES].head(50)
    shuffled = rows[list(reversed(C.FEATURES))]
    np.testing.assert_allclose(predict_proba(bundle, rows), predict_proba(bundle, shuffled), atol=1e-12)
    # higher score should mean more defaults: positive class orientation
    p = predict_proba(bundle, splits[C.FEATURES])
    assert splits[C.TARGET][p >= np.median(p)].mean() > splits[C.TARGET][p < np.median(p)].mean()


def test_shap_reconstructs_displayed_output(bundle, splits):
    explainer, units = make_shap_explainer(bundle)
    rows = splits[splits.split == "policy_val"][C.FEATURES].head(25)
    base, vals = shap_explain(bundle, explainer, rows)
    assert vals.shape == (25, len(C.FEATURES))
    out = explained_output(bundle, rows, units)
    np.testing.assert_allclose(base + vals.sum(1), out, atol=1e-5)
    if units == "probability":
        np.testing.assert_allclose(out, predict_proba(bundle, rows))


def test_onehot_groups_cover_each_column_once(bundle):
    M = groups_matrix(bundle["pipeline"])
    assert (M.sum(1) == 1).all() and (M.sum(0) >= 1).all()
    assert M[:, C.FEATURES.index("EDUCATION")].sum() == len(bundle["schema"]["EDUCATION"]["allowed"])


def test_shap_logistic_branch_reconstructs(bundle, splits):
    """The log-odds branch (used if logistic regression were selected) must also add up exactly."""
    from src.train import pipeline
    dev = splits[splits.split == "model_dev"].head(3000)
    lr = pipeline("Logistic Regression").fit(dev[C.FEATURES], dev[C.TARGET])
    lr_bundle = {**bundle, "pipeline": lr}
    explainer, units = make_shap_explainer(lr_bundle)
    assert units == "log-odds"
    rows = dev[C.FEATURES].head(10)
    base, vals = shap_explain(lr_bundle, explainer, rows)
    np.testing.assert_allclose(base + vals.sum(1), lr.decision_function(rows), atol=1e-6)


def test_lime_explains_the_displayed_probability(bundle, splits):
    row = splits[splits.split == "policy_val"][C.FEATURES].iloc[0].to_dict()
    r1 = lime_explain(bundle, row, seed=1, num_samples=500)
    r2 = lime_explain(bundle, row, seed=1, num_samples=500)
    assert r1["model_probability"] == pytest.approx(float(predict_proba(bundle, [row])[0]), abs=1e-9)
    np.testing.assert_allclose(r1["weights"], r2["weights"])  # same seed -> same explanation


def test_bundle_loads_with_provenance(bundle):
    meta = bundle["meta"]
    assert meta["model_version"] == C.MODEL_VERSION
    assert meta["dataset"]["xls_sha256"] == sha256(C.RAW_XLS)
    assert 0 < meta["threshold"] < 1
    assert len(bundle["background"]) == meta["background_size"] == 200
    bg_ids = set(meta["background_ids"])
    split = load_splits().set_index(C.ID_COL).split
    assert set(split[list(bg_ids)]) == {"model_dev"}  # training-only reference data
    assert json.loads((C.RELEASE_DIR / "metadata.json").read_text())["selected_model"] == meta["selected_model"]


def test_validation_rejects_bad_inputs(bundle, splits):
    good = {k: int(v) for k, v in splits[C.FEATURES].iloc[0].items()}
    assert validate(bundle, good)[0] == []
    for bad in [{"EDUCATION": 9}, {"MARRIAGE": -1}, {"PAY_0": 12}, {"AGE": 12}, {"LIMIT_BAL": 0},
                {"PAY_AMT1": -5}, {"BILL_AMT1": 10.5}, {"AGE": None}]:
        errors, _ = validate(bundle, {**good, **bad})
        assert errors, f"expected an error for {bad}"
    _, warnings = validate(bundle, {**good, "LIMIT_BAL": 5_000_000})
    assert any("outside the training range" in w for w in warnings)
