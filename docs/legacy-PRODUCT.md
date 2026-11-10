# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Primary: project evaluators.** Supervisors and examination panels judging an undergraduate ML project. They need to see quickly whether the method is sound, whether the results are honest, and whether the explanations really match the model. When audiences conflict, their needs win.
- **Secondary: students.** The three-person undergraduate team, who have intermediate Python and basic ML skills. They present, explain and defend the work, and other students use it to learn interpretable ML.
- **Secondary: researchers.** They inspect the protocol, results and explanation-stability evidence, and download outputs.

## Product Purpose

An academic research prototype, *Loan Default Predictability Using Interpretable Machine Learning: an empirical study of next-month credit-card default prediction and explanation stability*. It estimates the probability that an existing credit-card client defaults next month. It compares interpretable models with ensemble models under one protocol, explains individual and global predictions, and measures how stable and costly those explanations are.

Success means an evaluator can follow the whole chain within a short session: problem → data → frozen protocol → results → explanation → reliability → limitations. They should be able to check every claim against real outputs.

## Positioning

What sets the project apart is **explanation reliability evidence**, not the dashboard itself. The pilot measures LIME seed stability, a TreeSHAP determinism control, SHAP reference sensitivity, fidelity and runtime. The rest of the work follows a strict protocol: model and threshold frozen before the final test, development and test results kept separate, and SHAP checked to add back up to the displayed probability. A negative or inconclusive result counts as a valid outcome.

## Operating Context

- Shown both ways, equally often: as a **projected live demo** to a panel, and **hands-on on an evaluator's own laptop** afterwards. Content must stay readable from a distance and also work for self-paced exploration.
- Runs locally, single user, from a Python virtual environment. Started with `streamlit run app/streamlit_app.py`.
- The demo follows `docs/DEMO_SCRIPT.md` (about 10 minutes, ending with likely questions). Supporting documents: `README.md`, `docs/DATASET_CARD.md`, `docs/MODEL_CARD.md`, `docs/LIMITATIONS.md`, `PROJECT_BLUEPRINT.md`.

## Capabilities and Constraints

- **Stack (fixed):** one Streamlit application (`app/streamlit_app.py`) over offline-trained, versioned artifacts. Python, pandas, scikit-learn, XGBoost, SHAP, LIME, Plotly and Matplotlib. No separate backend, React, database, authentication or paid services. Design work must stay achievable within Streamlit's components, theming and limited custom CSS.
- **Four views** (multipage, each with its own URL): §1 Dataset & Methodology (scope, data, audit, frozen protocol, integrity checks, limitations); §2 Analyze Client (example selector, validated 22-field form, probability vs threshold, SHAP waterfall, on-demand LIME, what-if vs recorded client, JSON/HTML report); §3 Model Performance (development / policy validation / final test, curves, calibration, subgroup audit); §4 Explainability Lab (global SHAP, permutation, PDP/ICE, interpretable baselines, reliability pilot).
- **Scope wording is mandatory everywhere.** This is a historical credit-card default study (UCI dataset 350, Taiwan 2005), not an installment-loan approval system, and not for real lending decisions.
- **Terminology:**
  - "default" is the positive class.
  - "estimated default probability", "experimental threshold" and "flagged / not flagged" are research labels, not approval/rejection or a commercial credit score.
  - SHAP units are "percentage points of predicted default probability".
  - LIME weights are surrogate weights and are not comparable to SHAP values.
- **Only real dataset fields.** Inputs are the 22 eligible dataset fields; no salary, employment or loan-amount fields. Amounts are in NT$. `SEX` is excluded from the predictor and used only for the descriptive audit.
- **Causal language is forbidden.** Explanations and what-if results describe model associations, never causes or advice.

## Brand Commitments

- None confirmed. No institution branding, logo, team names or supervisor names are required yet (undecided; do not invent them).
- Voice: precise, candid and academic. State results and limitations plainly, including unflattering ones (for example, XGBoost scored marginally higher on the final test than the selected Random Forest).

## Evidence on Hand

- Real dataset: `data/raw/` (with SHA-256 checksums), the audit in `results/data_audit.json`, and splits in `data/manifests/`.
- Real results: `results/evaluation_summary.json`, the development, policy-validation and final-test CSVs, `results/interpretable_models.json`, and `results/stability/`.
- Frozen model: `artifacts/model_release/credit-default-v1.0.joblib`, plus 24 de-identified example clients from the final test set.
- 18 passing integrity and app smoke tests in `tests/`.
- Absent, and never to be fabricated: user studies, testimonials, deployment or production use, lender endorsement, fairness certification, and any performance numbers not in `results/`.

## Product Principles

1. **Evidence before polish.** Every number, chart and claim traces back to a saved artifact. Nothing on screen may be more confident than the evidence.
2. **Evaluators first.** Put the method, honest results and limitations where a panel finds them fast. Teaching depth and research detail sit one step deeper.
3. **Make the frozen protocol visible.** Development, policy-validation and final-test results always stay separate and clearly labelled.
4. **Explanations carry their units and caveats.** Each explanation states its method, reference, units, fidelity and non-causal status next to the explanation itself.
5. **Stay explainable by the team.** Prefer simple, standard Streamlit patterns that undergraduates can maintain and defend.

## Accessibility & Inclusion

- No formal standard or specific user need was confirmed (undecided).
- Practical requirement from the operating context: content must stay legible when projected as well as on a laptop screen.
