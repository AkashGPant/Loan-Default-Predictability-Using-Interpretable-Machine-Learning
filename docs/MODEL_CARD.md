# Model card — credit-default-v1.0

> Educational prototype for a **historical credit-card default** task. Not an installment-loan approval system and not for real lending decisions.

## Summary

| Item | Value |
|---|---|
| Version | `credit-default-v1.0` (`artifacts/model_release/credit-default-v1.0.joblib`) |
| Selected model | Random Forest: 200 trees, max_depth 12, min_samples_leaf 10, max_features 0.5, unweighted |
| Output shown to users | `predict_proba[:, 1]` of the fitted pipeline = estimated probability of default next month. No calibration layer. |
| Threshold | 0.2817: maximum default-class F1 on policy validation (ties → higher threshold) |
| Inputs | 22 dataset fields (see the dataset card). `ID`, the target and `SEX` are excluded. |
| Preprocessing | Numeric fields passed through (scaled only for logistic regression); EDUCATION and MARRIAGE one-hot encoded with `handle_unknown="ignore"`. Fitted inside each CV training fold via a scikit-learn `Pipeline`. |
| Bundle contents | fitted pipeline, feature schema with training ranges, threshold, metadata (seed, params, dataset SHA-256, package versions), 200-row SHAP background, LIME training statistics |
| Environment | Python 3.14.5, scikit-learn 1.9.1, XGBoost 3.4.1, SHAP 0.54.1, LIME 0.2.0.1, Windows 11, Intel64 Family 6 Model 170 CPU |

## Protocol

1. Stratified split with seed 42: 64% model development (19,197), 16% policy validation (4,805), 20% final test (5,998). Identical feature vectors stay together.
2. Shared stored 3-fold stratified CV on model development. Random search, scored by **average precision** (ROC-AUC and Brier also recorded). Budget: LR 6, tree 8, RF 6, XGBoost 10 configurations.
3. Class-weighting ablation on the same folds. Reported only; the protocol trains unweighted models.
4. Best configurations refit on model development, then scored on policy validation. Model chosen by highest policy-validation AP and its F1 threshold frozen. Calibration assessed. **Bundle saved before the final test was read.**
5. All five frozen models scored once on the final test.

Total training run: 193.5 s.

## Development (3-fold CV, best configuration per model)

| Model | Configs | Fits | Search time (s) | AP mean ± SD | ROC-AUC | Brier |
|---|---:|---:|---:|---:|---:|---:|
| Dummy (prior) | 1 | 3 | 0.2 | 0.221 ± 0.000 | 0.500 | 0.172 |
| Logistic Regression | 6 | 19 | 3.6 | 0.511 ± 0.016 | 0.726 | 0.144 |
| Decision Tree (shallow) | 8 | 25 | 4.0 | 0.514 ± 0.009 | 0.757 | 0.137 |
| Random Forest | 6 | 19 | 60.8 | 0.557 ± 0.010 | 0.781 | 0.134 |
| XGBoost | 10 | 31 | 86.1 | 0.558 ± 0.013 | 0.782 | 0.134 |

Class weighting (balanced / `scale_pos_weight`) changed CV AP by ≤ 0.003 for every model and worsened Brier by 0.036–0.061. This supports training without weights.

## Policy validation (selection set)

| Model | AP | ROC-AUC | Brier | ECE | Own threshold | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Logistic Regression | 0.488 | 0.722 | 0.147 | 0.045 | 0.304 | 0.564 | 0.459 | 0.506 |
| Decision Tree | 0.500 | 0.753 | 0.140 | 0.014 | 0.229 | 0.468 | 0.602 | 0.527 |
| **Random Forest** | **0.548** | 0.781 | 0.136 | 0.011 | 0.282 | 0.526 | 0.555 | 0.540 |
| XGBoost | 0.543 | 0.778 | 0.136 | 0.007 | 0.249 | 0.504 | 0.587 | 0.543 |

**Calibration decision.** Platt scaling, fitted on out-of-fold model-development predictions, changed the policy-validation Brier from 0.13578 to 0.13574 and the ECE from 0.0109 to 0.0091. This gain is negligible, so no calibration transformation was shipped. As a result, SHAP and LIME explain exactly the probability the dashboard displays.

## Final test (5,998 rows, 1,326 defaults, prevalence 0.221). Evaluated once, after freezing

| Model | AP | ROC-AUC | Brier | Threshold | Precision | Recall | F1 | Balanced acc. | Flag rate |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Dummy (prior) | 0.221 | 0.500 | 0.172 | 0.5 | 0.000 | 0.000 | 0.000 | 0.500 | 0.000 |
| Logistic Regression | 0.496 | 0.709 | 0.146 | 0.304 | 0.553 | 0.453 | 0.498 | 0.675 | 0.181 |
| Decision Tree | 0.510 | 0.750 | 0.138 | 0.229 | 0.471 | 0.588 | 0.523 | 0.701 | 0.276 |
| **Random Forest (selected)** | **0.550** | 0.775 | 0.135 | 0.282 | 0.534 | 0.559 | 0.546 | 0.710 | 0.231 |
| XGBoost | 0.557 | 0.780 | 0.135 | 0.249 | 0.508 | 0.585 | 0.544 | 0.712 | 0.255 |

- Selected model confusion matrix at 0.282: TN 4,025 · FP 647 · FN 585 · TP 741. At 0.5: TN 4,420 · FP 252 · FN 845 · TP 481.
- AP difference, Random Forest − Logistic Regression: **+0.055** (paired bootstrap 95% CI +0.036 to +0.072, 1,000 resamples).
- XGBoost's slightly higher test AP (+0.007) does **not** change the selection; doing so would tune on the test set.
- Academic recall-0.70 scenario: a threshold of 0.182 (set on validation) gives test recall 0.686, precision 0.406 and flag rate 0.374.

## Explanations

| Method | Configuration | Check |
|---|---|---|
| Local SHAP | `TreeExplainer`, interventional, `model_output="probability"`, explicit 200-row training-only background (seed 42). One-hot columns summed back to the original feature. | base + Σ contributions = displayed probability; max error 1.7e-8 on 500 rows. Reference value 0.2165 = mean prediction on the background. |
| Global SHAP | 500 model-development rows (not in the background) | Top mean \|SHAP\| (pp): PAY_0 7.2, LIMIT_BAL 2.4, PAY_2 2.4, BILL_AMT1 1.4, PAY_AMT2 1.3 |
| Permutation importance | Policy validation, AP, 10 repeats | AP drop: PAY_0 0.197, PAY_2 0.019, LIMIT_BAL 0.015, PAY_4 0.010 |
| PDP/ICE | PAY_0, LIMIT_BAL, PAY_AMT1; 400 rows; 2nd–98th percentile grid | Describes model response only; correlated features are held fixed |
| LIME | Quartile discretisation, kernel width 3.52, 2,000 samples (5,000 optional), default class | Shows model probability, surrogate value, \|difference\| and local R² |
| Baselines | Logistic coefficients (per SD / per category); shallow tree rules (`export_text`) | `results/interpretable_models.json` |

The SHAP units are **probability points** (the app shows them as percentage points). If logistic regression were ever selected, the code switches to a linear explainer and labels the units as **log-odds**; a test checks that this path also reconstructs exactly.

## Explanation reliability pilot (`results/stability/`)

30 policy-validation clients spread across the score range. Top-5 Jaccard is averaged within each client first; 95% CIs are bootstrapped over clients.

| Comparison | Mean top-5 Jaccard (95% CI) |
|---|---|
| TreeSHAP, identical configuration × 10 (determinism control) | 1.000 |
| TreeSHAP, 5 different 200-row backgrounds | 0.821 (0.785–0.854) |
| LIME, 2,000 samples × 10 seeds (30 clients) | 0.536 (0.484–0.593) |
| LIME, 2,000 samples × 10 seeds (same 10 clients as below) | 0.520 (0.474–0.574) |
| LIME, 5,000 samples × 10 seeds (10 clients) | 0.693 (0.631–0.747) |
| LIME (seed 0) vs TreeSHAP, cross-method | 0.460 (0.401–0.518) |

- Signs of shared top-5 features almost always agree (LIME 0.997, SHAP backgrounds 1.000). Instability mostly comes from **which** features make the top five, not their direction.
- LIME local fidelity is weak for this model: median |model − surrogate| is 0.057 (2,000 samples) and 0.046 (5,000); median local R² is 0.15 and 0.14.
- Runtime (this laptop): LIME median 0.31 s at 2,000 samples and 0.39 s at 5,000. TreeSHAP takes a median of 0.28 s per client with a 200-row interventional background.
- **Interpretation (pilot):** fixed-configuration TreeSHAP is deterministic, which is not the same as robust; changing the reference sample changes the top-5 set for many clients (mean Jaccard 0.82; swapping a single feature already gives 0.67). LIME rankings are substantially seed-dependent at 2,000 samples. A larger budget improves stability at a small runtime cost but does not improve fidelity.

## Descriptive subgroup audit (final test, threshold 0.282)

| Group | n | Defaults | Prevalence | Mean predicted | TPR | FPR | Precision | Brier |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| SEX female (2) | 3,598 | 766 | 0.213 | 0.218 | 0.560 | 0.130 | 0.539 | 0.130 |
| SEX male (1) | 2,400 | 560 | 0.233 | 0.228 | 0.557 | 0.152 | 0.527 | 0.144 |
| Age 21–29 | 1,910 | 427 | 0.224 | 0.234 | 0.581 | 0.151 | 0.525 | 0.135 |
| Age 30–39 | 2,196 | 452 | 0.206 | 0.205 | 0.535 | 0.118 | 0.540 | 0.130 |
| Age 40–49 | 1,342 | 311 | 0.232 | 0.220 | 0.531 | 0.134 | 0.545 | 0.141 |
| Age 50+ | 550 | 136 | 0.247 | 0.250 | 0.632 | 0.191 | 0.521 | 0.143 |

These figures are descriptive only. There are no intervals on group differences, and excluding `SEX` from the model does not establish fairness.

## Intended use and out-of-scope uses

- **Intended:** coursework, demonstrations of evaluation protocol and explanation reliability, and discussion of interpretable ML.
- **Out of scope:** any real credit, lending, pricing, collections or employment decision; any population other than the 2005 Taiwanese card clients in the dataset; reading explanations as causal advice.

See [LIMITATIONS.md](LIMITATIONS.md) for the full list.
