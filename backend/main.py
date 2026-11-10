"""Local CreditLens API. No training or client-profile persistence."""
import json
import time
from functools import lru_cache
from threading import Lock
from typing import Literal, Annotated
import joblib
import numpy as np
import pandas as pd
import shap
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, StrictInt, create_model, Field
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from src import config as C
from src.inference import predict_proba, validate, to_frame
from src.explain import make_shap_explainer, shap_explain, lime_explain
from ml.export_models import REGISTRY
from backend.contracts import PredictionResponse, ShapResponse, LimeResponse

app = FastAPI(title="CreditLens research API", version="1.1", description="Historical next-month credit-card default research. No lending decisions.")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173","http://127.0.0.1:5173"],
    allow_methods=["GET","POST"], allow_headers=["Content-Type"])

Client = create_model("Client", __config__=ConfigDict(extra="forbid"),
    **{k: (Annotated[StrictInt, Field(ge=-1000000000, le=1000000000)], ...) for k in C.FEATURES})

class Request(BaseModel):
    model_config = ConfigDict(extra="forbid")
    model: str
    client: Client

class ExplanationRequest(Request):
    method: Literal["shap","lime"] = "shap"

def read_json(path):
    if not path.exists():
        raise HTTPException(503, "Saved research output unavailable; run the documented offline workflow.")
    return json.loads(path.read_text(encoding="utf-8-sig"))

@lru_cache(maxsize=1)
def registry():
    if not REGISTRY.exists():
        raise HTTPException(503, "Model release unavailable. Run python -m ml.export_models offline.")
    return joblib.load(REGISTRY)

def bundle(name):
    value = registry()["models"].get(name)
    if value is None:
        raise HTTPException(404, "Unknown model")
    return value

def checked(req):
    b = bundle(req.model)
    row = req.client.model_dump()
    errors, warnings = validate(b, row)
    if errors:
        raise HTTPException(422, [{"loc":["body","client",e.split()[0]], "msg":e, "type":"value_error"} for e in errors])
    return b, row, warnings

def provenance(b):
    return {"model":b["meta"]["selected_model"],"model_version":b["meta"]["model_version"],
        "threshold":b["meta"]["threshold"],"positive_class":1,"output_units":"probability",
        "horizon":"Next month (October 2005)","dataset_sha256":b["meta"]["dataset"]["xls_sha256"]}

@app.get("/api/health")
def health():
    try:
        r = registry()
        return {"ready":True,"version":r["version"]}
    except HTTPException as e:
        raise HTTPException(503, e.detail)

@app.get("/api/models")
def models():
    r = registry()
    return {"default_model":r["default_model"],"version":r["version"],"research_note":r["research_note"],
        "models":[{**provenance(b),"default":name==r["default_model"]} for name,b in r["models"].items()]}

@app.get("/api/schema")
def schema():
    b = bundle(registry()["default_model"])
    return {"fields":b["schema"],"features":C.FEATURES,"status_note":C.PAY_STATUS_NOTE,
        "months":list(reversed(C.HIST_MONTHS)),"excluded":[C.ID_COL,C.TARGET,C.SENSITIVE]}

@app.get("/api/examples")
def examples():
    df = pd.read_csv(C.RELEASE_DIR / "example_clients.csv")
    return [{"id":r["example"],"client":{k:int(r[k]) for k in C.FEATURES}} for r in df.to_dict("records")]

@app.post("/api/predict", response_model=PredictionResponse)
def predict(req: Request):
    b,row,warnings = checked(req)
    p = float(predict_proba(b,[row])[0])
    return {**provenance(b),"probability":p,"classification":"Flagged for research review" if p>=b["meta"]["threshold"] else "Below experimental threshold",
        "warnings":warnings,"inputs":row}

# Only model explainer objects are cached. Entered profiles and local outputs are never cached or written.
@lru_cache(maxsize=5)
def explainer(name, version):
    b = bundle(name)
    est = b["pipeline"]["model"]
    if isinstance(est, DummyClassifier):
        return None, Lock()
    if isinstance(est, LogisticRegression):
        bg = to_frame(b["background"]).to_numpy()
        def probability(values):
            return b["pipeline"].predict_proba(pd.DataFrame(values, columns=C.FEATURES))[:,1]
        return shap.Explainer(probability, shap.maskers.Independent(bg, max_samples=200), algorithm="permutation", seed=C.SEED), Lock()
    return make_shap_explainer(b)[0], Lock()

@app.post("/api/explain", response_model=ShapResponse | LimeResponse)
def explain(req: ExplanationRequest):
    b,row,_ = checked(req)
    t0 = time.perf_counter()
    if req.method == "lime":
        result = lime_explain(b,row,seed=C.SEED)
        result["weights"] = result["weights"].tolist()
        return {**provenance(b),"method":"LIME","units":"local surrogate weights",**result}
    e, lock = explainer(req.model, b["meta"]["model_version"])
    with lock:
        if e is None:
            base, values = float(predict_proba(b,[row])[0]), np.zeros(len(C.FEATURES))
        elif isinstance(b["pipeline"]["model"], LogisticRegression):
            ex = e(to_frame([row]).to_numpy(), max_evals=450, silent=True)
            base, values = float(ex.base_values[0]), ex.values[0]
        else:
            bases, vals = shap_explain(b,e,[row])
            base, values = float(bases[0]), vals[0]
    p = float(predict_proba(b,[row])[0])
    error = abs(base+float(values.sum())-p)
    if error>1e-5:
        raise HTTPException(500,"Explanation reconstruction failed; no inconsistent explanation returned.")
    return {**provenance(b),"method":"SHAP","units":"probability","reference":base,
        "probability":p,"reconstruction_error":error,"tolerance":1e-5,
        "background":"200 model-development clients; fixed seed 42",
        "configuration":"Permutation SHAP, 450 evaluations, probability output" if isinstance(b["pipeline"]["model"],LogisticRegression) else "Interventional TreeSHAP, probability output" if e is not None else "Constant predictor; zero contributions",
        "runtime_s":time.perf_counter()-t0,
        "contributions":[{"feature":k,"label":C.DESCRIPTIONS[k][0],"value":float(v)} for k,v in zip(C.FEATURES,values)]}

@app.get("/api/performance")
def performance():
    return read_json(C.RESULTS_DIR/"evaluation_summary.json")

@app.get("/api/global")
def global_outputs():
    meta = read_json(C.EXPLAIN_DIR/"global_meta.json")
    with np.load(C.EXPLAIN_DIR/"shap_global.npz") as data:
        values = np.abs(data["values"]).mean(axis=0)
    return {"meta":meta,"importance":[{"feature":k,"label":C.DESCRIPTIONS[k][0],"value":float(v)} for k,v in zip(C.FEATURES,values)],
        "permutation":pd.read_csv(C.EXPLAIN_DIR/"permutation_importance.csv").to_dict("records"),
        "pdp":read_json(C.EXPLAIN_DIR/"pdp_ice.json")}

@app.get("/api/stability")
def stability():
    return read_json(C.RESULTS_DIR/"stability"/"summary.json")

@app.get("/api/methodology")
def methodology():
    r=registry()
    return {"audit":read_json(C.AUDIT_JSON),"release":{k:v for k,v in r.items() if k!="models"},
        "legacy_model":read_json(C.RELEASE_DIR/"metadata.json"),
        "documents":{name:(C.ROOT/"docs"/name).read_text(encoding="utf-8-sig") for name in ["DATASET_CARD.md","MODEL_CARD.md","LIMITATIONS.md"]}}

DOWNLOADS={"development.csv":C.RESULTS_DIR/"dev_cv_results.csv","final-test.csv":C.RESULTS_DIR/"final_test_results.csv",
    "policy-validation.csv":C.RESULTS_DIR/"policy_val_results.csv","performance.json":C.RESULTS_DIR/"evaluation_summary.json",
    "stability.json":C.RESULTS_DIR/"stability"/"summary.json","methodology.json":C.AUDIT_JSON}
@app.get("/api/download/{name}")
def download(name:str):
    if name not in DOWNLOADS or not DOWNLOADS[name].exists():
        raise HTTPException(404,"Unknown or unavailable research download")
    return FileResponse(DOWNLOADS[name], filename=name)

