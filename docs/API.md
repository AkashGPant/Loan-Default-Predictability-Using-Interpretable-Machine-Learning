# CreditLens local API
Start from the project root:
```powershell
.venv\Scripts\python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```
Interactive OpenAPI: http://127.0.0.1:8000/docs
Machine-readable schema: http://127.0.0.1:8000/openapi.json

| Method | Path | Purpose |
|---|---|---|
| GET | /api/health | Readiness; 503 when release unavailable |
| GET | /api/models | All five frozen comparators, versions, thresholds and default |
| GET | /api/schema | Eligible fields, units, recorded ranges and category labels |
| GET | /api/examples | 24 de-identified held-out client profiles |
| POST | /api/predict | Validated positive-class probability |
| POST | /api/explain | SHAP or LIME; separate from prediction |
| GET | /api/performance | Saved development, policy and final-test evidence |
| GET | /api/global | Saved v1.0 Random Forest SHAP, permutation and PDP/ICE |
| GET | /api/stability | Saved v1.0 Random Forest reliability pilot |
| GET | /api/methodology | Audit, release provenance and original study documents |
| GET | /api/download/{name} | Allowlisted CSV/JSON evidence downloads |

Prediction request: {"model":"XGBoost","client":{...all 22 integer fields from /api/schema...}}.
Explanation requests add "method":"shap" or "method":"lime".
Use /api/examples to obtain a valid complete profile.

Missing, fractional, boolean, string and extra fields return 422 with detail entries:
{"loc":["body","client","AGE"],"msg":"...","type":"..."}.
Allowed categorical codes and biological/financial domain bounds are checked separately.
Out-of-development numeric values produce warnings (not silent clipping); cross-field combinations are flagged.
Numeric transport bounds are ±1,000,000,000 to reject implausibly huge payload integers before conversion.

Prediction and explanation responses are validated Pydantic contracts and include model/version, threshold,
positive-class orientation, units, horizon and dataset checksum.
SHAP returns original-feature attributions, reference, reconstruction error, tolerance and settings.
LIME returns model/surrogate probabilities, absolute difference, local R², seed, sample count and runtime.

The React client uses a same-origin Vite /api proxy to 127.0.0.1:8000.
CORS allows only localhost/127.0.0.1 port 5173. Both servers bind loopback.
No database, authentication, profile persistence, startup training or request-time training.
Model objects and explainers are cached by release/model identity; client inputs/results are not cached.
Restart the backend after replacing model artifacts. Do not load untrusted joblib files.
Model/data versions are in artifacts/model_release/creditlens-v1.1.json and results/data_audit.json.
