"""Shared constants: paths, seeds, and the eligible feature schema.

Feature descriptions and units follow the UCI dataset documentation
(https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
RAW_ZIP = RAW_DIR / "uci_350.zip"
RAW_XLS = RAW_DIR / "default of credit card clients.xls"
PROCESSED_CSV = ROOT / "data" / "processed" / "credit_default.csv"
SPLIT_MANIFEST = ROOT / "data" / "manifests" / "split_manifest.csv"
AUDIT_JSON = ROOT / "results" / "data_audit.json"

RELEASE_DIR = ROOT / "artifacts" / "model_release"
EXPLAIN_DIR = ROOT / "artifacts" / "explanations"
RESULTS_DIR = ROOT / "results"

MODEL_VERSION = "credit-default-v1.0"
BUNDLE_PATH = RELEASE_DIR / f"{MODEL_VERSION}.joblib"

DATASET_URL = "https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip"
DATASET_PAGE = "https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients"
DATASET_CITATION = (
    "Yeh, I. (2009). Default of Credit Card Clients [Dataset]. "
    "UCI Machine Learning Repository. https://doi.org/10.24432/C55S3H"
)
DATASET_LICENSE = "CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)"

SEED = 42
ID_COL = "ID"
TARGET = "default"  # renamed from "default payment next month"; 1 = default (positive class)
SENSITIVE = "SEX"   # kept for descriptive audit only, never a predictor

HIST_MONTHS = ["Sep 2005", "Aug 2005", "Jul 2005", "Jun 2005", "May 2005", "Apr 2005"]
PAY_STATUS = ["PAY_0", "PAY_2", "PAY_3", "PAY_4", "PAY_5", "PAY_6"]  # original UCI names (no PAY_1)
BILL_AMTS = [f"BILL_AMT{i}" for i in range(1, 7)]
PAY_AMTS = [f"PAY_AMT{i}" for i in range(1, 7)]
CATEGORICAL = ["EDUCATION", "MARRIAGE"]
NUMERIC = ["LIMIT_BAL", "AGE"] + PAY_STATUS + BILL_AMTS + PAY_AMTS
FEATURES = ["LIMIT_BAL", "EDUCATION", "MARRIAGE", "AGE"] + PAY_STATUS + BILL_AMTS + PAY_AMTS

CATEGORY_LABELS = {
    "EDUCATION": {1: "graduate school", 2: "university", 3: "high school", 4: "others",
                  0: "undocumented code 0", 5: "undocumented code 5", 6: "undocumented code 6"},
    "MARRIAGE": {1: "married", 2: "single", 3: "others", 0: "undocumented code 0"},
}
PAY_STATUS_NOTE = ("-1 = paid duly; 1..8 = payment delay of that many months; 9 = nine months and above. "
                   "Codes -2 and 0 appear in the data but are not defined in the UCI documentation.")

DESCRIPTIONS = {
    "LIMIT_BAL": ("Credit limit (individual + family/supplementary credit)", "NT$"),
    "EDUCATION": ("Education level (recorded code)", "category"),
    "MARRIAGE": ("Marital status (recorded code)", "category"),
    "AGE": ("Age", "years"),
}
for col, month in zip(PAY_STATUS, HIST_MONTHS):
    DESCRIPTIONS[col] = (f"Repayment status, {month}", "months of delay (code)")
for col, month in zip(BILL_AMTS, HIST_MONTHS):
    DESCRIPTIONS[col] = (f"Bill statement amount, {month}", "NT$")
for col, month in zip(PAY_AMTS, HIST_MONTHS):
    DESCRIPTIONS[col] = (f"Amount of previous payment, {month}", "NT$")


def label(col):
    """Readable label used in every chart: 'PAY_0 · Repayment status, Sep 2005'."""
    return f"{col} · {DESCRIPTIONS[col][0]}" if col in DESCRIPTIONS else col


SCOPE_NOTE = ("Historical credit-card default study (Taiwan, 2005; UCI dataset 350). "
              "Predicts next-month default for existing card clients. It is NOT an installment-loan "
              "approval system and must not be used for real lending decisions.")
