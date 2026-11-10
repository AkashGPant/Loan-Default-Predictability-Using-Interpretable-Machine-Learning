# Product: CreditLens

<!-- impeccable:product-schema 1 -->

## Platform

Web: React and TypeScript frontend, Python FastAPI backend, and offline-trained versioned ML artifacts. The earlier Streamlit application remains under `app/` as a legacy implementation.

## Users

Primary users are project evaluators checking an undergraduate research project's method, evidence and explanation correctness. Secondary users are the student team presenting and maintaining it, and researchers inspecting results. The workspace supports projected demonstrations and self-paced exploration on laptops, with usable smaller-screen layouts.

## Product Purpose

CreditLens is an academic prototype for *Loan Default Predictability Using Interpretable Machine Learning*. It estimates next-month credit-card default for historical Taiwanese clients using April–September 2005 records. Its central sequence is client profile → estimated risk → explanation → research evidence. It is not a lending decision system.

Success means an evaluator can analyze a real de-identified record, inspect an explanation of the displayed probability, compare saved experimental results, and understand the limitations within one session.

## Positioning

The distinctive evidence is the explanation-reliability pilot: LIME seed variation, fixed TreeSHAP determinism, separate SHAP reference sensitivity, local fidelity and runtime. Negative and inconclusive results remain legitimate findings. All displayed research results trace to actual saved artifacts.

## Operating Context

Runs locally as a single-user prototype. Start FastAPI on loopback port 8000 and Vite on port 5173 using the commands in README.md. Vite proxies `/api` to FastAPI; the API permits only the documented local frontend origins. There is no database, authentication or default profile persistence. Entered profiles live in frontend memory; export is an explicit user action. Training and expensive global experiments run offline, never at server startup or in prediction requests.

## Capabilities and Constraints

- `/analyze` is the default: choose a held-out example and one of five frozen models, edit 22 eligible fields, predict, inspect SHAP, optionally request LIME, compare a what-if profile, and export JSON/CSV or a printable report.
- `/performance` compares policy-validation and final-test evidence, with development CV separately identified. It includes AP, ROC-AUC, precision, recall, F1, balanced accuracy, Brier, thresholds, curves, confusion matrices and calibration.
- `/lab` shows saved global SHAP, repeated permutation importance, PDP/ICE, the current local explanation, and the reliability pilot. Global evidence stays bound to its named predictor.
- `/methodology` exposes provenance, audit, partitions, eligible fields, preprocessing, explanation settings, architecture and limitations. Original study documents are labeled as historical documents.
- Client and selected-model state remain consistent across relevant routes. Changing inputs/model invalidates local explanations; stale prediction displays are marked outdated and older asynchronous responses cannot replace a newer selection.
- Inputs use actual dataset fields and NT$ units. Identifier, target and recorded sex are excluded from predictors. Sex remains available for descriptive subgroup auditing; exclusion does not remove proxy bias.
- Default is the positive class. Use estimated default probability, experimental threshold, and flagged/not flagged language. Never frame the result as approval, rejection or financial advice.
- SHAP explains the displayed complete-pipeline probability, with original-feature contributions and reconstruction tolerance of 1e-5 probability units. Display contributions in percentage points. LIME weights are surrogate weights; show its approximation, pointwise difference and local R² separately.
- Scenarios, SHAP, LIME and PDP describe model behavior and associations, never causal effects. No calibrator is shipped.

## Brand Commitments

CreditLens — Interpretable credit-risk research. Voice is precise, candid and academic. The authorized replacement uses a calm light analytical workspace, warm neutral background, white surfaces, charcoal-green text, restrained deep teal actions, and Source Sans 3. Contribution direction uses orange for raises and blue for lowers, accompanied by labels and signs. DESIGN.md records the implemented tokens. Do not invent institutional branding, endorsements or personal identities.

## Evidence on Hand

Real UCI records and checksums are under `data/` and `results/data_audit.json`; frozen splits and folds are under `data/manifests/`. Saved evaluation and explanation results are under `results/` and `artifacts/explanations/`. The all-model release is `artifacts/model_release/creditlens-v1.1.joblib`, with release metadata alongside it.

The earlier v1.0 release selected Random Forest using policy-validation AP. CreditLens v1.1 defaults to XGBoost using highest stored development CV AP. The exporter reconstructs the original frozen comparator configurations and verifies AP, ROC-AUC and Brier against existing results; all five reproduced exactly in the validated environment. No new tuning is performed. Final-test evidence predates this migration and is not a newly untouched evaluation. Saved global explanations and reliability experiments remain Random Forest / credit-default-v1.0, explicitly labeled independently of the local model selection.

The migration's verification records include 30 passing API/integrity tests and three passing browser workflows, plus a production frontend build. See `results/react-api-tests.xml`, `results/browser-tests.json`, and `.impeccable/review/` for evidence; these checks are not a certification of production readiness or a new research benchmark.

## Product Principles

1. Every number and claim traces to a saved artifact or the current inference response.
2. Let evaluators operate the analysis immediately and inspect supporting evidence one route away.
3. Keep development, policy validation, final test, and release history distinct.
4. Keep units, reference, model version, fidelity and limitations beside explanations.
5. Favor simple maintainable React/FastAPI patterns and frozen, reproducible inference contracts.

## Accessibility & Inclusion

Persistent labels, visible keyboard focus, skip navigation, semantic tables, chart captions, labeled contribution direction, responsive table scrolling, and reduced-motion support are implemented. Functional transitions do not delay results. Mobile inputs retain readable text sizing. No formal accessibility certification or user study is claimed.
