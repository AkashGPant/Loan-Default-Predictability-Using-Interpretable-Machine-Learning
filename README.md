# CreditLens
## Loan Default Predictability Using Interpretable Machine Learning
Interpretable credit-risk research: a React/TypeScript frontend and Python FastAPI backend over
offline-trained UCI Default of Credit Card Clients models.

Historical next-month credit-card default (Taiwan, 2005). Research estimates, not lending decisions.
The four routes are Analyze Client (default), Model Performance, Explainability Lab, and Dataset & Methodology.

## Start the included prototype
Run these commands from **C:\Users\AKASH\Desktop\Loan project**.
The real data, frozen models and measured research outputs are already included.

Terminal 1:
```powershell
.venv\Scripts\python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```
Terminal 2:
```powershell
cd frontend
npm.cmd run dev
```
Open http://127.0.0.1:5173. API documentation: http://127.0.0.1:8000/docs.
Keep both terminals running. Stop with Ctrl+C.

## Clean installation
Validated environment: Python 3.14.5 and Node 24.16.0 on Windows.
```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r backend/requirements.txt
cd frontend
npm.cmd ci
npm.cmd run build
```
If the existing .venv is present, reuse it. The pinned Python ML versions in requirements.txt match
the serialized research bundle. requirements-api-lock.txt records the complete installed environment.
frontend/package-lock.json locks frontend dependencies. No secrets or environment variables are required.
Vite proxies /api to loopback port 8000; frontend port is 5173 and configured as strict.
To preview the production build, run npm.cmd run preview instead of npm.cmd run dev.

## Offline data and ML workflow
Run from project root, never from the API process:
```powershell
New-Item -ItemType Directory -Force data/raw
curl.exe -L -o data/raw/uci_350.zip "https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip"
.venv\Scripts\python -m src.data
.venv\Scripts\python -m src.train
.venv\Scripts\python -m src.explain
.venv\Scripts\python -m src.stability
.venv\Scripts\python -m ml.export_models
```
Skip acquisition when the original raw files are already present. These commands regenerate artifacts;
save a checkpoint before changing the experimental configuration. Training and explanation experiments
can take several minutes. Requests only load artifacts and run inference/local explanations.

Original study: 30,000 actual UCI records, duplicate groups kept together, approximately 64/16/20
development/policy/final-test partitions, shared three-fold CV, preprocessing inside folds, five models.
The source/license/checksum/class audit is in results/data_audit.json and docs/DATASET_CARD.md.
Original acquisition time was not separately recorded; the preparation timestamp is retained.

## Release and research honesty
The prior v1.0 release selected Random Forest using policy-validation AP.
CreditLens v1.1 defaults to XGBoost using the highest **stored development CV AP**.
ml.export_models reconstructs the original frozen comparators from their saved configurations on
model-development rows and checks their AP, ROC-AUC and Brier scores against existing evidence.
All five reproduced exactly in this environment. No new tuning is performed.

The final-test results already existed before this migration. They are reproduced evidence, not a
newly untouched evaluation. Global explanations and the reliability pilot remain explicitly tied
to **Random Forest / credit-default-v1.0**, independent of the selected local predictor.
Original study documents retained in the methodology view describe that earlier release.

SHAP explains the displayed probability. Trees use interventional TreeSHAP; logistic regression uses
permutation SHAP over the complete probability function, avoiding log-odds/probability confusion.
A constant dummy model has zero contributions. Reconstruction tolerance is 1e-5 probability units.
No calibrator is shipped. LIME reports surrogate fidelity and pointwise error.

## Verification
```powershell
.venv\Scripts\python -m pytest tests/test_api.py tests/test_integrity.py -q --junitxml=results/react-api-tests.xml
cd frontend
npm.cmd run build
npm.cmd test
```
Browser tests use installed Microsoft Edge via Playwright. Both services must already be running.
The tests cover examples, input edits/validation, model switching, SHAP/LIME, scenarios, JSON/CSV,
print/PDF, all routes, stale responses, backend failure/retry and mobile overflow.
results/browser-tests.json, results/react-api-tests.xml and .impeccable/review/*.png hold evidence.
The preserved Streamlit smoke tests can still run separately; Streamlit is no longer the primary UI.

## Files
- frontend/ — React, TypeScript, Vite, typed API client, Plotly and browser tests
- backend/ — FastAPI endpoints, request/response contracts
- src/ — preserved offline data, tuning, evaluation and explanation workflow
- ml/export_models.py — versioned all-model release, development-based default
- data/ — original files, processed CSV and frozen manifests
- artifacts/model_release/ — original v1.0 bundle and creditlens-v1.1 all-model bundle
- artifacts/explanations/, results/ — actual saved research evidence
- docs/API.md — API and local communication
- docs/DEMO_SCRIPT.md — demonstration sequence
- docs/IMPLEMENTATION_PROGRESS.md — recovery notes and checkpoint status
- checkpoints/ — verified source archives with relative paths and SHA-256 manifests
- app/ — retained earlier Streamlit implementation

## Save a checkpoint
```powershell
.venv\Scripts\python scripts/checkpoint.py checkpoint-label
```
Each ZIP preserves source-relative paths and a CHECKPOINT_MANIFEST.json with source hashes and model
artifact hashes. It omits dependencies, build outputs and large data/model files, which remain in the project.
Restore into a separate empty folder first when comparing versions; do not blindly overwrite current work.

## Limitations
Local educational prototype; no prospective validation, production security, fairness certification,
or causal claim. Small tuning and pilot budgets. Plotly is lazy-loaded but is a large chart dependency.
Profiles are held only in memory; exports are explicit user actions.
