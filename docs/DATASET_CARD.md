# Dataset card — UCI Default of Credit Card Clients (dataset 350)

**Scope:** historical credit-card default study. Existing card clients of one Taiwanese bank, history April–September 2005, outcome = default on the next (October 2005) payment. This is **not** installment-loan or new-applicant data.

## Source and licence

| Item | Value |
|---|---|
| Official page | https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients |
| Download URL used | https://archive.ics.uci.edu/static/public/350/default+of+credit+card+clients.zip |
| Citation | Yeh, I. (2009). Default of Credit Card Clients [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C55S3H |
| Original paper | Yeh, I.-C., & Lien, C.-H. (2009). Expert Systems with Applications, 36, 2473–2480. DOI 10.1016/j.eswa.2007.12.020 |
| Licence | CC BY 4.0 — attribution required; transformations documented here |
| Retrieved | 30 Oct 2026 (HTTP 200, 5,539,494 bytes) |
| Raw files (kept unchanged) | `data/raw/uci_350.zip`, `data/raw/default of credit card clients.xls` |
| SHA-256 (zip) | `56c885f84457f6680f8438f02bfcdac9579323d8a94465ee5f26e32baa727602` |
| SHA-256 (xls) | `30c6be3abd8dcfd3e6096c828bad8c2f011238620f5369220bd60cfc82700933` |

If the raw file is missing, `python -m src.data` stops and prints download instructions. It never substitutes synthetic data.

## Transformations

1. Read the XLS with the header on the second row (the first row holds X1..X23 labels).
2. Renamed `default payment next month` → `default`. No other value changes.
3. Wrote `data/processed/credit_default.csv` and the split manifest `data/manifests/split_manifest.csv` (ID → split, CV fold).

## Column roles

| Column(s) | Role | Meaning (UCI) | Unit |
|---|---|---|---|
| `ID` | **excluded** (identifier) | Row identifier | — |
| `default` | **target** | 1 = default next month, 0 = no default. Positive class = 1 | — |
| `SEX` | **excluded from predictor**; used only for descriptive subgroup audit | 1 = male, 2 = female | code |
| `LIMIT_BAL` | predictor | Given credit, includes individual and family/supplementary credit | NT$ |
| `EDUCATION` | predictor (one-hot) | 1 grad school, 2 university, 3 high school, 4 others | code |
| `MARRIAGE` | predictor (one-hot) | 1 married, 2 single, 3 others | code |
| `AGE` | predictor | Age | years |
| `PAY_0, PAY_2..PAY_6` | predictor (ordinal number) | Repayment status Sep, Aug, Jul, Jun, May, Apr 2005. −1 = paid duly; 1..8 = months of delay; 9 = 9+ months | code |
| `BILL_AMT1..6` | predictor | Bill statement amount, Sep → Apr 2005 | NT$ |
| `PAY_AMT1..6` | predictor | Amount of previous payment, Sep → Apr 2005 | NT$ |

The UCI file has no `PAY_1`; the original name `PAY_0` is kept to avoid confusion with other sources. There is no salary, employment, loan amount or loan purpose field, and the app does not invent one.

**Feature availability:** every predictor is recorded on or before the September 2005 statement, i.e. before the October outcome. Past repayment history makes this an **account-monitoring** task; those fields would not exist for a first-time applicant.

## Audit results (from `results/data_audit.json`)

| Check | Result |
|---|---|
| Rows / columns | 30,000 / 25 |
| `ID` unique | yes |
| Missing values | 0 |
| Target | 23,364 no default, 6,636 default (22.12%) |
| Duplicate feature vectors (ignoring ID and target) | 108 rows in 52 groups; 21 groups have conflicting targets |
| Undocumented `EDUCATION` codes (0, 5, 6) | 345 rows |
| Undocumented `MARRIAGE` code 0 | 54 rows |
| Undocumented `PAY_*` codes (−2, 0) | 120,334 cells (most common values) |
| `PAY_2..PAY_6` code 1 | almost absent (28, 4, 2, 0, 0 rows) while `PAY_0` has 3,688 — the coding differs between months |
| "Delay grows ≤ 1 month per month" rule | violated 6,209 times, so it is not used as a plausibility check |
| Negative bill amounts | 3,932 cells (kept: credit balances are plausible) |
| Negative payment amounts | 0 |

**Policy.** All rows kept. Undocumented codes are kept as recorded, not treated as missing; the app accepts only codes seen in training and labels undocumented ones. Duplicate feature vectors cannot be shown to be the same person, so they are kept, but each group is forced into one partition and one CV fold so identical rows never sit on both sides of a split.

## Partitions (seed 42, stratified on target)

| Partition | Rows | Defaults | Prevalence | Use |
|---|---:|---:|---:|---|
| Model development (64%) | 19,197 | 4,246 | 22.12% | 3-fold CV tuning (fold sizes 6,394 / 6,399 / 6,404), refit, SHAP/LIME background |
| Policy validation (16%) | 4,805 | 1,064 | 22.14% | Model choice, threshold, calibration check, permutation importance, stability cohort |
| Final test (20%) | 5,998 | 1,326 | 22.11% | Evaluated once after freezing; source of de-identified dashboard examples |
