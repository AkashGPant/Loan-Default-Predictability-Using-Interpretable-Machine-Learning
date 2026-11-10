"""Dataset preparation: verify the raw UCI file, audit it, and freeze the split manifest.

Run:  python -m src.data
"""
import hashlib
import json
import zipfile
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold, train_test_split

from src import config as C

RETRIEVAL_HELP = f"""Raw dataset not found at {C.RAW_XLS}.
Download it from the official UCI page and place the zip in data/raw/:
  curl -L -o data/raw/uci_350.zip "{C.DATASET_URL}"
  (or open {C.DATASET_PAGE} and click Download)
Then run `python -m src.data` again. No synthetic substitute is used."""


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_raw():
    """Read the original XLS (header is on the second sheet row) and rename the target."""
    if not C.RAW_XLS.exists():
        if not C.RAW_ZIP.exists():
            raise FileNotFoundError(RETRIEVAL_HELP)
        with zipfile.ZipFile(C.RAW_ZIP) as z:
            z.extract(C.RAW_XLS.name, C.RAW_DIR)
    df = pd.read_excel(C.RAW_XLS, header=1, engine="xlrd")  # original .xls format
    return df.rename(columns={"default payment next month": C.TARGET})


def load_processed():
    return pd.read_csv(C.PROCESSED_CSV)


def load_splits():
    """Return the processed frame with its frozen 'split' and 'cv_fold' columns."""
    df = load_processed()
    manifest = pd.read_csv(C.SPLIT_MANIFEST)
    return df.merge(manifest, on=C.ID_COL, validate="one_to_one")


def audit(df):
    X = df.drop(columns=[C.ID_COL, C.TARGET])
    dup_mask = X.duplicated(keep=False)
    dups = df[dup_mask]
    conflicting = int(dups.groupby(list(X.columns))[C.TARGET].nunique().gt(1).sum()) if len(dups) else 0
    codes = {c: {str(k): int(v) for k, v in df[c].value_counts().sort_index().items()}
             for c in [C.SENSITIVE] + C.CATEGORICAL + C.PAY_STATUS}
    # Delay can grow by at most one month per month: PAY(t) >= 1 implies PAY(t-1) >= PAY(t) - 1.
    viol = 0
    for cur, prev in zip(C.PAY_STATUS[:-1], C.PAY_STATUS[1:]):
        viol += int(((df[cur] >= 2) & (df[prev] < df[cur] - 1)).sum())
    return {
        "rows": len(df), "columns": list(df.columns),
        "id_unique": bool(df[C.ID_COL].is_unique),
        "missing_values": int(df.isna().sum().sum()),
        "target_counts": {str(k): int(v) for k, v in df[C.TARGET].value_counts().sort_index().items()},
        "target_prevalence": float(df[C.TARGET].mean()),
        "target_mapping": "1 = default payment next month (Oct 2005), 0 = no default",
        "duplicate_feature_rows": int(dup_mask.sum()),
        "duplicate_feature_groups": int(dups[list(X.columns)].drop_duplicates().shape[0]),
        "duplicate_groups_with_conflicting_target": conflicting,
        "category_codes": codes,
        "undocumented_codes": {
            "EDUCATION": int(df["EDUCATION"].isin([0, 5, 6]).sum()),
            "MARRIAGE": int((df["MARRIAGE"] == 0).sum()),
            "PAY_status_-2_or_0": int(df[C.PAY_STATUS].isin([-2, 0]).sum().sum()),
        },
        "negative_bill_amount_cells": int((df[C.BILL_AMTS] < 0).sum().sum()),
        "negative_payment_amount_cells": int((df[C.PAY_AMTS] < 0).sum().sum()),
        "delay_progression_violations": viol,
        "ranges": {c: [float(df[c].min()), float(df[c].max())] for c in C.FEATURES},
        "excluded_from_predictors": {C.ID_COL: "identifier", C.TARGET: "target",
                                     C.SENSITIVE: "kept only for descriptive subgroup audit"},
        "policy": ("All rows kept. Undocumented codes are kept as recorded (not treated as missing). "
                   "Identical feature vectors are kept but forced into the same partition and CV fold."),
    }


def make_manifest(df):
    """Stratified 64/16/20 split plus 3 CV folds inside model development; duplicate groups stay together."""
    ids, y = df[C.ID_COL].to_numpy(), df[C.TARGET].to_numpy()
    dev_ids, test_ids = train_test_split(ids, test_size=0.20, stratify=y, random_state=C.SEED)
    dev_y = df.set_index(C.ID_COL).loc[dev_ids, C.TARGET].to_numpy()
    md_ids, pv_ids = train_test_split(dev_ids, test_size=0.20, stratify=dev_y, random_state=C.SEED)
    split = pd.Series("model_dev", index=ids)
    split[pv_ids], split[test_ids] = "policy_val", "final_test"

    group = df.drop(columns=[C.ID_COL, C.TARGET]).astype(str).agg("|".join, axis=1).to_numpy()
    first = pd.Series(ids, index=ids).groupby(group).transform("first")  # first ID of each identical group
    split = split[first.to_numpy()].set_axis(ids)

    md = split[split == "model_dev"].index.to_numpy()
    md_y = df.set_index(C.ID_COL).loc[md, C.TARGET].to_numpy()
    fold = pd.Series(-1, index=ids)
    for k, (_, va) in enumerate(StratifiedKFold(3, shuffle=True, random_state=C.SEED).split(md, md_y)):
        fold[md[va]] = k
    fold[md] = fold[first[md].to_numpy()].to_numpy()
    return pd.DataFrame({C.ID_COL: ids, "split": split.to_numpy(), "cv_fold": fold.to_numpy()})


def main():
    df = load_raw()
    missing = set(C.FEATURES + [C.ID_COL, C.TARGET, C.SENSITIVE]) - set(df.columns)
    assert not missing, f"Unexpected schema, missing columns: {missing}"
    report = audit(df)
    report["source"] = {"url": C.DATASET_URL, "page": C.DATASET_PAGE, "citation": C.DATASET_CITATION,
                        "license": C.DATASET_LICENSE, "zip_sha256": sha256(C.RAW_ZIP) if C.RAW_ZIP.exists() else None,
                        "xls_sha256": sha256(C.RAW_XLS), "original_filename": C.RAW_XLS.name,
                        "prepared_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    C.PROCESSED_CSV.parent.mkdir(parents=True, exist_ok=True)
    C.SPLIT_MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    C.AUDIT_JSON.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(C.PROCESSED_CSV, index=False)
    manifest = make_manifest(df)
    manifest.to_csv(C.SPLIT_MANIFEST, index=False)
    merged = df.merge(manifest, on=C.ID_COL)
    report["splits"] = {s: {"rows": int((g := merged[merged.split == s]).shape[0]),
                            "defaults": int(g[C.TARGET].sum()), "prevalence": float(g[C.TARGET].mean())}
                        for s in ["model_dev", "policy_val", "final_test"]}
    report["cv_fold_sizes"] = {str(k): int(v) for k, v in manifest.cv_fold.value_counts().sort_index().items()}
    C.AUDIT_JSON.write_text(json.dumps(report, indent=2))
    print(json.dumps({k: report[k] for k in ["rows", "missing_values", "target_counts", "duplicate_feature_rows",
                                             "duplicate_groups_with_conflicting_target", "undocumented_codes",
                                             "delay_progression_violations", "splits"]}, indent=2))


if __name__ == "__main__":
    main()
