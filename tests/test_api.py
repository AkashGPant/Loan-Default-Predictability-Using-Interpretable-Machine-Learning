import numpy as np
import pytest
from fastapi.testclient import TestClient
from backend.main import app, registry, explainer
from src.inference import predict_proba
from src import config as C

@pytest.fixture(scope="module")
def api():
    return TestClient(app)

@pytest.fixture(scope="module")
def row(api):
    return api.get("/api/examples").json()[8]["client"]

def test_catalog_and_saved_evidence(api):
    assert api.get("/api/health").json()["ready"]
    assert len(api.get("/api/models").json()["models"])==5
    assert set(api.get("/api/schema").json()["features"])==set(C.FEATURES)
    for path in ["performance","global","stability","methodology"]:
        assert api.get("/api/"+path).status_code==200
    for path in ["development.csv","final-test.csv","policy-validation.csv","performance.json","stability.json","methodology.json"]:
        assert api.get("/api/download/"+path).status_code==200
    assert api.get("/api/download/unknown").status_code==404

@pytest.mark.parametrize("model",["Dummy (prior)","Logistic Regression","Decision Tree (shallow)","Random Forest","XGBoost"])
def test_api_matches_offline_and_shap_reconstructs(api,row,model):
    payload={"model":model,"client":row}
    response=api.post("/api/predict",json=payload)
    assert response.status_code==200,response.text
    p=response.json()
    b=registry()["models"][model]
    assert p["probability"]==pytest.approx(float(predict_proba(b,[row])[0]),abs=1e-9)
    assert p["threshold"]==b["meta"]["threshold"]
    s=api.post("/api/explain",json={**payload,"method":"shap"})
    assert s.status_code==200,s.text
    e=s.json()
    assert [c["feature"] for c in e["contributions"]]==C.FEATURES
    assert abs(e["reference"]+sum(c["value"] for c in e["contributions"])-p["probability"])<1e-5
    assert e["units"]=="probability"
    # Input insertion order never changes inference.
    reverse=dict(reversed(list(row.items())))
    assert api.post("/api/predict",json={"model":model,"client":reverse}).json()["probability"]==pytest.approx(p["probability"],abs=1e-12)

@pytest.mark.parametrize("patch",[{"AGE":12},{"AGE":None},{"AGE":True},{"AGE":30.5},{"AGE":"30"},{"LIMIT_BAL":0},{"LIMIT_BAL":10**100},{"PAY_0":12},{"PAY_AMT1":-1},{"SEX":1},{"ID":12}])
def test_field_errors(api,row,patch):
    r=api.post("/api/predict",json={"model":"XGBoost","client":{**row,**patch}})
    assert r.status_code==422,r.text
    assert isinstance(r.json()["detail"],list)
    assert r.json()["detail"][0]["loc"][-1] in patch

def test_missing_and_unknown(api,row):
    missing={k:v for k,v in row.items() if k!="AGE"}
    assert api.post("/api/predict",json={"model":"XGBoost","client":missing}).status_code==422
    assert api.post("/api/predict",json={"model":"unknown","client":row}).status_code==404
    assert api.options("/api/predict",headers={"Origin":"https://untrusted.example","Access-Control-Request-Method":"POST"}).status_code==400

def test_lime_and_scenario(api,row):
    p=api.post("/api/predict",json={"model":"XGBoost","client":row}).json()
    result=api.post("/api/explain",json={"model":"XGBoost","client":row,"method":"lime"})
    assert result.status_code==200,result.text
    l=result.json()
    assert l["model_probability"]==pytest.approx(p["probability"],abs=1e-9)
    assert l["abs_difference"]==pytest.approx(abs(l["model_probability"]-l["surrogate_probability"]))
    changed={**row,"PAY_0":2}
    q=api.post("/api/predict",json={"model":"XGBoost","client":changed}).json()
    assert q["inputs"]["PAY_0"]==2
    assert row["PAY_0"]!=2 or q["probability"]==p["probability"]
    warning=api.post("/api/predict",json={"model":"XGBoost","client":{**row,"LIMIT_BAL":5000000}})
    assert warning.status_code==200 and warning.json()["warnings"]
