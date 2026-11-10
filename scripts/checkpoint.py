"""Save source preserving relative paths; omit installed dependencies and large immutable data."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import sys
import zipfile
ROOT=Path(__file__).resolve().parents[1]
name=sys.argv[1]
if not name.replace("-","").replace("_","").isalnum():
    raise SystemExit("Use an alphanumeric checkpoint label")
out=ROOT/"checkpoints"/(name+".zip")
out.parent.mkdir(exist_ok=True)
folders=["backend","frontend","ml","src","tests","scripts","docs"]
exclude={"node_modules","__pycache__","dist","test-results","playwright-report"}
paths=[]
for folder in folders:
    paths += [p for p in (ROOT/folder).rglob("*") if p.is_file() and not any(x in exclude for x in p.relative_to(ROOT).parts)]
paths += [p for p in ROOT.iterdir() if p.is_file() and p.suffix in [".md",".txt",".ini",".json",".ps1"]]
paths += list((ROOT/"artifacts"/"model_release").glob("*.json"))
paths += [ROOT/".impeccable"/"design.json", ROOT/".impeccable"/"surfaces"/"creditlens-react.md"]
paths += [p for p in (ROOT/".impeccable"/"review").glob("*.png")]
paths += [ROOT/"results"/n for n in ["react-api-tests.xml","browser-tests.json","sample-prediction-report.pdf"] if (ROOT/"results"/n).exists()]
with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
    for p in paths:
        z.write(p,p.relative_to(ROOT).as_posix())
    z.writestr("CHECKPOINT_MANIFEST.json",json.dumps({"created_utc":datetime.now(timezone.utc).isoformat(),
        "files":{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        "external_artifacts":{p.relative_to(ROOT).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/"artifacts"/"model_release").glob("*.joblib")}},indent=2))
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    assert len(z.namelist())==len(set(z.namelist()))
print(f"Verified checkpoint: {out} ({len(paths)} files)")
