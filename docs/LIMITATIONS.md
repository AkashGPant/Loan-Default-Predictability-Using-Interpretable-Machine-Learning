# Remaining limitations

This is an educational prototype. It is unsuitable for real lending or credit decisions.

## Data and task
- **Wrong product for "loan" claims.** The data cover revolving credit-card accounts, not installment loans. Results do not transfer to loan origination.
- **Old, single-source data.** One Taiwanese bank, April–September 2005. There is no evidence the model transfers to other countries, institutions, time periods or economic conditions.
- **Account monitoring, not applicant scoring.** The strongest predictors are recent repayment-status codes, which only exist for clients who already have an account.
- **Undocumented codes.** EDUCATION 0/5/6, MARRIAGE 0 and PAY_* −2/0 are not defined by UCI. PAY_2..PAY_6 almost never use code 1, while PAY_0 often does, which suggests the coding differs between months. All codes were kept as recorded, and the model learns from them as they are.
- **Duplicate feature vectors** (108 rows) cannot be shown to be the same person. They were kept, but forced into one partition each.
- **Random holdout.** The final test is a random 20% of the same population, not a later time period. It does not measure drift.

## Modelling and evaluation
- **Small tuning budget** (6–10 random configurations × 3 folds per model). Better configurations probably exist. CV scores are optimistic development estimates.
- **Selection vs test winner.** Random Forest was selected on policy validation, and XGBoost scored marginally higher on the final test. The difference is within the noise you would expect, and the selection was not changed.
- **No recalibration.** The probabilities are the raw model output. Calibration was assessed (ECE ≈ 0.01 on policy validation), but scores are only meaningful for this population and default rate.
- **One threshold** (max F1 on policy validation). It is an academic choice, not a cost-justified business policy. No monetary costs were assumed.
- **Uncertainty.** Only the selected-vs-logistic AP difference has a bootstrap interval. The other differences have no interval and are not tested for significance. There was no seed-sensitivity study of model training.
- **Ordinal treatment of PAY_*.** Repayment-status codes are used as numbers. This suits trees but forces a straight-line effect in logistic regression, which may understate the baseline.
- **Skewed amounts** were standardised but not log-transformed for logistic regression.

## Fairness
- `SEX` is excluded from the predictor, but **this does not remove bias**: other fields can act as proxies.
- The subgroup audit is descriptive only: one test split, no intervals for group differences, two variables (SEX, age bands). Race, income and other protected attributes are not in the data and were not inferred.

## Explanations
- SHAP values and LIME weights describe **associations in this model's output**, not causes. What-if and PDP/ICE changes can create profiles that never occur in reality.
- SHAP uses an *interventional* reference of 200 training rows. Attributions change with that reference (see the reliability pilot), and correlated inputs (the six bill amounts) split credit between them unpredictably.
- LIME uses its default quartile discretisation and independent feature sampling. Its perturbations include non-integer and unrealistic combinations, which were not counted or filtered. Its fidelity indicator is a heuristic based on LIME's own in-sample R² and the model-vs-surrogate gap, not an independent neighbourhood test.
- Local explanations are only provided for the selected model. The baselines are explained through coefficients and rules.

## Stability pilot
- 30 clients, 10 seeds, 5 backgrounds, and one model and configuration: a pilot, not a benchmark. It was run on the development cohort (policy validation) and not replicated on the final test.
- Runtimes depend on the machine (recorded in `results/stability/summary.json`).

## Engineering
- Single-user local app. No authentication, no persistence of entered data, and no input logging.
- Exact results may differ in the last decimal places across machines because random forest and XGBoost use multiple threads.
- Tested on Windows 11 with Python 3.14.5 only.
