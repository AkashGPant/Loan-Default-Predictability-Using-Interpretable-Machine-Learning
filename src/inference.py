"""Load the frozen bundle, validate client inputs, and predict. Used by the app and tests alike."""
import joblib
import numpy as np
import pandas as pd

from src import config as C


def load_bundle(path=C.BUNDLE_PATH):
    if not path.exists():
        raise FileNotFoundError(f"Model bundle not found at {path}. Run `python -m src.train` first.")
    bundle = joblib.load(path)
    assert bundle["meta"]["model_version"] == C.MODEL_VERSION, "Bundle version does not match src/config.py"
    assert list(bundle["pipeline"].feature_names_in_) == C.FEATURES, "Bundle feature order mismatch"
    return bundle


def to_frame(rows):
    """Order columns exactly as the training schema and cast to integers (all UCI fields are integer)."""
    df = pd.DataFrame(rows) if not isinstance(rows, pd.DataFrame) else rows
    return df[C.FEATURES].astype("int64").reset_index(drop=True)


def predict_proba(bundle, rows):
    """Estimated probability of default next month (positive class = 1)."""
    pipe = bundle["pipeline"]
    pos = list(pipe.classes_).index(1)
    return pipe.predict_proba(to_frame(rows))[:, pos]


def validate(bundle, client):
    """Return (errors, warnings). Errors block prediction; warnings flag unusual or unsupported values."""
    schema, errors, warnings = bundle["schema"], [], []
    for col in C.FEATURES:
        s, v = schema[col], client.get(col)
        name = C.label(col)
        if v is None or (isinstance(v, float) and np.isnan(v)):
            errors.append(f"{name}: value is required.")
            continue
        if float(v) != int(float(v)):
            errors.append(f"{name}: must be a whole number (got {v}).")
            continue
        v = int(float(v))
        if s["kind"] == "categorical":
            if v not in s["allowed"]:
                errors.append(f"{name}: code {v} is not a recorded category; allowed {s['allowed']}.")
            elif "undocumented" in s["labels"].get(str(v), ""):
                warnings.append(f"{name}: code {v} occurs in the data but is undocumented by UCI.")
        elif s["kind"] == "ordinal":
            if v not in s["allowed"]:
                errors.append(f"{name}: repayment status must be an integer from -2 to 9 (got {v}).")
            elif v > s["max"]:
                warnings.append(f"{name}: status {v} is above the training maximum ({s['max']}).")
        else:
            if col == "LIMIT_BAL" and v <= 0:
                errors.append(f"{name}: credit limit must be positive.")
            if col == "AGE" and not 18 <= v <= 100:
                errors.append(f"{name}: age must be between 18 and 100.")
            if col in C.PAY_AMTS and v < 0:
                errors.append(f"{name}: payment amount cannot be negative.")
            if not s["min"] <= v <= s["max"]:
                warnings.append(f"{name}: {v:,} is outside the training range [{s['min']:,}, {s['max']:,}]; "
                                "the model is extrapolating.")
    if errors:
        return errors, warnings
    warnings += plausibility(client)
    return errors, warnings


def plausibility(client):
    """Cross-field checks for combinations that are possible to type but rare in this data.

    A 'delay grows by at most one month per month' rule was audited and rejected: the recorded
    PAY_* codes violate it 6,209 times (see results/data_audit.json)."""
    out = []
    for col in C.BILL_AMTS + C.PAY_AMTS:
        if int(client[col]) > 2 * int(client["LIMIT_BAL"]):
            out.append(f"{col} ({int(client[col]):,}) exceeds twice the credit limit ({int(client['LIMIT_BAL']):,}); "
                       "fewer than 0.3% of real clients look like this.")
    return out
