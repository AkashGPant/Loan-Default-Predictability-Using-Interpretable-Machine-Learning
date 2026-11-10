"""§1 Dataset & Methodology: scope, data, audit, protocol, integrity checks, limitations."""
import xml.etree.ElementTree as ET

import streamlit as st

import ui
from src import config as C

meta = ui.get_bundle()["meta"]
ui.need(C.AUDIT_JSON, "python -m src.data")
audit = ui.read_json(C.AUDIT_JSON)

ui.page_header("§1", "Dataset & Methodology",
               "What is predicted, from which data, under which frozen protocol, and what the study cannot claim.",
               [("Historical credit-card study", False), ("Not for lending decisions", True)])
st.html(f'<div class="scope">{ui.esc(C.SCOPE_NOTE)} Positive class = default on the October 2005 payment. '
        "The recorded SEX field is excluded from the predictor and kept only for a descriptive audit; "
        "this does not remove bias, because other fields can act as proxies.</div>")

ui.section("1.1", "Question")
st.markdown("Using information recorded up to the September 2005 statement, estimate the probability that an "
            "existing credit-card client defaults on the next payment; compare interpretable and ensemble models "
            "under one protocol; and measure how reliable and costly their explanations are. Past repayment "
            "history is used, so this is **account monitoring**, not new-applicant underwriting.")

ui.section("1.2", "Data")
src = audit["source"]
ui.html_table(["Item", "Value"], [
    ["Source", f'<a href="{C.DATASET_PAGE}">UCI Machine Learning Repository, dataset 350</a>'],
    ["Citation", ui.esc(C.DATASET_CITATION)], ["Licence", ui.esc(C.DATASET_LICENSE)],
    ["Raw file", f"{ui.esc(src['original_filename'])} · SHA-256 <code>{src['xls_sha256'][:16]}…</code>"],
    ["Rows / missing values", f"{audit['rows']:,} / {audit['missing_values']}"],
    ["Outcome", f"{audit['target_counts']['1']:,} defaults, {audit['target_counts']['0']:,} non-defaults "
                f"(prevalence {audit['target_prevalence']:.2%})"],
    ["Currency / period", "New Taiwan dollars (NT$) · history April–September 2005"]])
ui.caption("Table 1.1", "Dataset provenance. The raw file is kept unchanged; only the target column was renamed.",
           "results/data_audit.json")

roles = [[f"<b>{c}</b>", ui.esc(C.DESCRIPTIONS[c][0]), ui.esc(C.DESCRIPTIONS[c][1]), "predictor"] for c in C.FEATURES]
roles = [["ID", "Row identifier", "—", "excluded"], ["default", "Default payment next month (1 = yes)", "0/1", "target"],
         ["SEX", "Recorded sex (1 male, 2 female)", "code", "audit only"]] + roles
with st.expander(f"Column roles: {len(C.FEATURES)} predictors, 3 excluded", expanded=False):
    ui.html_table(["Column", "Meaning (UCI)", "Unit", "Role"], roles)
    st.caption(C.PAY_STATUS_NOTE)
ui.caption("Table 1.2", "Column roles. No salary, employment or loan-amount field exists in this dataset, "
                        "and none is invented.", "src/config.py")

ui.section("1.3", "Audit findings")
u = audit["undocumented_codes"]
ui.html_table(["Check", "Result", "Policy"], [
    ["Duplicate feature vectors", f"{audit['duplicate_feature_rows']} rows in {audit['duplicate_feature_groups']} groups; "
     f"{audit['duplicate_groups_with_conflicting_target']} with conflicting outcomes", "Kept; each group held in one partition and fold"],
    ["Undocumented EDUCATION codes (0, 5, 6)", f"{u['EDUCATION']} rows", "Kept as recorded, labelled undocumented"],
    ["Undocumented MARRIAGE code 0", f"{u['MARRIAGE']} rows", "Kept as recorded"],
    ["Undocumented repayment codes (−2, 0)", f"{u['PAY_status_-2_or_0']:,} cells", "Kept; most common values"],
    ["'Delay grows ≤ 1 month per month' rule", f"violated {audit['delay_progression_violations']:,} times",
     "Rejected as a plausibility check"],
    ["Negative bill amounts", f"{audit['negative_bill_amount_cells']:,} cells", "Kept (credit balances)"]])
ui.caption("Table 1.3", "Raw-file audit, run before any split or model.", "results/data_audit.json")

ui.section("1.4", "Frozen protocol")
s = audit["splits"]
# partition fills are a teal ramp (not model colours); labels sit below in ink, never on the fills
parts = [("model_dev", "Model development", "3-fold CV tuning", "#C9D8D5"),
         ("policy_val", "Policy validation", "model + threshold chosen", "#7FA7A2"),
         ("final_test", "Final test", "evaluated once, after freezing", ui.TEAL)]
total = audit["rows"]
bar = "".join(f'<div style="flex:{s[k]["rows"]};background:{c}"></div>' for k, _, _, c in parts)
labels = "".join(f'<div style="flex:{s[k]["rows"]}"><b>{s[k]["rows"]:,} · {s[k]["rows"] / total:.0%}</b>{n}<br>{u}</div>'
                 for k, n, u, _ in parts)
st.html(f'<p style="margin:.2rem 0 0"><b style="font-size:1.6rem">{total:,}</b> clients, stratified split '
        f'(seed {meta["seed"]}) <span class="stamp" style="margin-left:.6rem">Test evaluated once</span></p>'
        f'<div class="split" role="img" aria-label="64% model development, 16% policy validation, 20% final test">{bar}</div>'
        f'<div class="split-labels">{labels}</div>')
ui.caption("Figure 1.1", "Partitions and their single use. Default prevalence is "
           + ", ".join(f"{v['prevalence']:.2%}" for v in s.values()) + " respectively.",
           "data/manifests/split_manifest.csv")
st.markdown(f"""
1. All learned preprocessing (scaling, one-hot encoding) is fitted inside training folds through a scikit-learn pipeline.
2. Five models share the same stored CV folds and a small random-search budget, scored by **average precision**.
3. The model with the best policy-validation AP (**{meta['selected_model']}**) and its F1-maximising threshold
   (**{meta['threshold']:.4f}**) were saved as `{meta['model_version']}` *before* the final test was read.
4. Calibration was assessed and no calibration layer was added, so every explanation explains the exact probability shown.
""")

ui.section("1.5", "Integrity checks")
junit = C.RESULTS_DIR / "integrity_tests.xml"
if junit.exists():
    cases = ET.parse(junit).getroot().iter("testcase")
    rows = []
    for tc in cases:
        failed = tc.find("failure") is not None or tc.find("error") is not None
        skipped = tc.find("skipped") is not None
        mark = "fail" if failed else ("" if skipped else "pass")
        label = "failed" if failed else ("not run" if skipped else "passed")
        name = tc.get("name").replace("test_", "").replace("_", " ").replace("[", " · ").rstrip("]")
        rows.append([f'<span class="mk {mark}"></span>{label}', ui.esc(name),
                     ui.esc(tc.get("classname").split(".")[-1])])
    ui.html_table(["Status", "Check", "Suite"], rows)
    ui.caption("Table 1.4", f"Automated checks from the last `pytest` run ({len(rows)} cases): filled = passed, "
               "hollow = not run, orange = failed.", "results/integrity_tests.xml")
else:
    ui.awaiting("Integrity check results are not available yet.", "Run `python -m pytest -q` to generate results/integrity_tests.xml.")

ui.section("1.6", "Limitations")
st.markdown("""
- One Taiwanese bank, 2005; random (not time-based) holdout; no evidence of transfer to other lenders, countries or years.
- Several recorded codes are undocumented by UCI and are used as recorded.
- One academic threshold (max F1); no monetary costs assumed.
- Explanations describe associations in this model's output, never causes or advice.
""")
ui.awaiting("Seed-sensitivity study of model training, bootstrap intervals for subgroup differences, and a final-test "
            "replication of the stability pilot.", "Planned in PROJECT_BLUEPRINT.md; not yet run. See docs/LIMITATIONS.md.")
with st.expander("Model and dataset versions"):
    st.json({k: meta[k] for k in ["model_version", "selected_model", "selected_params", "threshold", "threshold_rule",
                                  "output", "dataset", "trained_utc", "python", "packages"]})
