# Loan Default Predictability Using Interpretable Machine Learning

## Project blueprint and development strategy

Prepared: 30 October 2026. Status: planning only; implementation requires the user's explicit approval.

**Recommendation:** Build a reproducible credit-default research prototype using the UCI Default of Credit Card Clients dataset, four contrasting classifiers, SHAP explanations, a focused LIME comparison, and a small Streamlit dashboard. Make **explanation stability and computational cost** the main research contribution. Plan six weeks for three students working about 15 hours each per week.

The dataset models credit-card default rather than installment-loan default. Keep the institutional project title if required, but use the subtitle **“An empirical study of next-month credit-card default prediction and explanation stability.”** State this boundary in the synopsis, dashboard, and report. If installment loans are mandatory, resolve that requirement before selecting the dataset; the LendingClub route needs a separate access and outcome-definition review.

### Evidence and assumptions

- **Verified:** linked repository metadata, dataset licenses stated by UCI, publication identities, and capabilities described in official documentation.
- **Proposed:** model choices, experimental settings, sample sizes, thresholds, architecture, milestones, and acceptance criteria below. These are design decisions, not research findings.
- **Unverified until acquisition:** exact class counts for the selected file, category anomalies, duplicate counts, missingness in a downloaded version, package compatibility, runtime, and achievable predictive performance.
- **Planning assumptions:** three undergraduate students; intermediate Python; basic ML; an ordinary CPU laptop with 8–16 GB RAM; no GPU or paid service; no institutional borrower records. The six-week budget is 270 person-hours, including contingency. A solo student should budget about 12–18 weeks at 15–20 hours per week or reduce scope.
- No model has been trained, no dataset downloaded, and no performance result is claimed in this blueprint. Internet verification was performed on 30 October 2026; access conditions can change.

## 1. Problem understanding, objectives, and scope

### Real-world problem

Credit providers need to estimate whether a borrower will fail to meet a specified repayment obligation within a defined period. Mistaking a future defaulter for a low-risk borrower can increase losses; incorrectly flagging a reliable borrower can restrict access to credit. Good research therefore needs a precise outcome, reliable probabilities, and an explicit treatment of false positives and false negatives.

Some traditional systems use fixed rules, manual judgment, or linear scorecards. Rules can miss interactions and become outdated; manual processes can be inconsistent. Linear scorecards are often transparent and useful, but a simple specification may miss nonlinear patterns. Complex ML can capture those patterns while making its reasoning harder to inspect. Do not assume traditional systems are uniformly weak or that a boosted model must win.

Interpretable ML has two roles here:

1. **Interpretability by design:** a regularized logistic model or shallow tree exposes its mathematical structure or decision rules.
2. **Post-hoc explainability:** SHAP and LIME help inspect the behavior of a more complex fitted predictor.

Explanations can help researchers identify suspicious features, compare behavior across borrowers, and discover unstable explanations. They do not establish that a model is correct, unbiased, or suitable for lending. The distinction between interpretable models and explanations of opaque models is a central point in [Rudin, 2019](https://www.nature.com/articles/s42256-019-0048-x).

### Problem statement

> Using information available at a defined observation cutoff, estimate the probability of the dataset's subsequent default outcome, compare interpretable and ensemble classifiers under the same evaluation protocol, and quantify the reliability and cost of their prediction explanations.

For the recommended dataset, the unit is one existing credit-card client and the operational task is next-month default prediction. This is an existing-account monitoring study, not a new-loan approval model. Past repayment records can be legitimate predictors for this task; they would be unavailable for a first-time applicant without account history.

### Objectives and evidence of completion

| Objective | Evidence |
|---|---|
| Establish a defensible prediction task | Target definition, observation cutoff, feature allowlist, dataset card |
| Compare model families fairly | Shared split manifest, tuning budget, cross-validation results, locked final evaluation |
| Evaluate discrimination and probabilities | ROC and precision–recall curves, calibration plot, Brier score, threshold metrics |
| Explain global and individual model behavior | Global SHAP summary, individual waterfall, permutation importance, LIME comparison, PDP/ICE |
| Measure explanation reliability | Repeated-explanation protocol, stability distributions, local fidelity checks, timing measurements |
| Deliver an inspectable prototype | Validated input form, model selection, risk score, explanation, results dashboard, export |
| Document limitations honestly | Model card, subgroup audit, generalization limits, reproducibility instructions |

### Methodology

Use a CRISP-DM-style sequence: problem definition → source and label audit → split → fold-contained preprocessing → baselines and tuning → probability and threshold assessment → explanation experiments → dashboard integration → final locked evaluation and reporting.

### Expected outcomes

A reproducible comparison, an interactive explanation prototype, and a measured account of when explanation rankings remain stable or change. A negative result—such as no useful gain over logistic regression or substantial LIME instability—is a valid research outcome when the experiment is sound.

### Scope

**Include:** one primary dataset; four models; one probability/threshold policy; global and local explanations; one focused stability experiment; descriptive subgroup analysis; a local single-user dashboard; downloadable research outputs.

**Exclude:** loan approval/rejection, bank integration, identity verification, document OCR, credit-bureau APIs, production deployment, real applicant data, causal financial advice, real-time retraining, elaborate authentication, mobile apps, and deep learning without a separate research reason.

Practical applications are educational credit-risk analysis, researcher model inspection, and demonstration of monitoring concepts. The prototype is not evidence that the model transfers to a bank, a new country, or contemporary Indian lending.

## 2. Dataset research and selection

### Comparison

Feature counts below distinguish predictors from targets and identifiers. A dataset family such as LendingClub does not have a universal row count.

| Dataset and source | Size and target | Quality and preprocessing | Explainability suitability and main risk |
|---|---|---|---|
| [UCI Default of Credit Card Clients](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients) | 30,000 records; 23 predictors, with a separate ID and binary default target. Source reports no missing values. Measure exact imbalance after acquisition. | Decode categorical/status values; preserve history order and currency units; exclude ID; audit undocumented values rather than assuming every integer is continuous. | Best primary choice: manageable repeated experiments and recognizable financial features. Historical behavior makes it account monitoring; do not relabel it as origination underwriting. |
| [UCI Statlog German Credit](https://archive.ics.uci.edu/dataset/144/statlog+german+credit+data) | 1,000 records; 20 predictors; good/bad credit-risk label rather than a clearly specified forward default horizon. Verify label counts in the acquired file. | Mixed categories and numeric fields; source reports no missing values. Its coding documentation requires caution. | Useful historical baseline, but small samples create uncertain metrics and explanation rankings. Prefer the corrected version below. |
| [UCI South German Credit](https://archive.ics.uci.edu/dataset/522/south+german+credit) | 1,000 credits: 700 good and 300 bad; 20 predictors plus target. UCI's headline says 21 features, while its description identifies 20 predictors. | Corrected coding documentation for the German benchmark. Data are from 1973–1975; bad credits were deliberately oversampled. | Optional replication dataset. Historical oversampling means the sample's 30% bad-credit share is not a population default rate. It is not independent of the Statlog source data. |
| LendingClub historical loan files; see the [primary research case](https://journals.sagepub.com/doi/10.1089/big.2018.0092) and [Kaggle competition data page](https://www.kaggle.com/c/lending-club/data) | Records, fields, and outcome prevalence depend on vintage, release, maturity filter, and target construction. The cited competition page lists a 57-column version; this is not the full historical corpus. Exact row count is unresolved for a usable release. | Missingness, changing schemas, evolving loan statuses, and potentially updated historical attributes require a detailed audit. | Strong installment-loan relevance and possible time-based evaluation. Highest leakage and censoring risk; not recommended as the default six-week dataset. |

The three UCI pages state **CC BY 4.0**: preserve attribution, source links, and transformation notes. LendingClub access and reuse rights must be established for the exact release; the cited competition version is subject to competition rules. The historical official download endpoint could not be verified as accessible in this review. A mirror's availability or license label alone is not sufficient evidence about the underlying data rights.

Also consider [Home Credit Default Risk](https://www.kaggle.com/competitions/home-credit-default-risk) for a later extension. Its official data and rules pages were not readable through the research tool, so this blueprint does not present its row counts, exact prevalence, or reuse terms as verified. Its relational structure would increase preprocessing and explanation work. It is not needed to complete this project.

### Recommendation and decision gate

Choose **UCI Default of Credit Card Clients** for the main six-week study. It offers accessible provenance, a stated license, sufficient rows for held-out evaluation, and a compact schema for repeated explanations. Optionally repeat a small part of the study on South German Credit; do not pool the datasets or transfer a fitted preprocessing pipeline between them.

Before implementation, confirm with the supervisor that the credit-card scope fits the academic title. This is the only material scope assumption that could force a dataset change. If installment loans are required, allocate an initial acquisition gate to LendingClub and freeze a usable, permission-compatible vintage before promising its size or timetable.

### Acquisition and quality checklist

Record source URL, download date, file checksum, original filename, license, target mapping, column roles, units, and exclusions. Keep raw files immutable. Inspect duplicates without automatically deleting different people who happen to share feature values; prevent verified repeated records from crossing splits. Inspect target disagreement within identical feature vectors separately.

For the primary dataset, create a data dictionary and an input contract before UI development. Decide explicitly how to represent repayment statuses and unknown categories. Do not silently treat unexplained negative codes as missing or assume every negative financial balance is erroneous. Fit any imputation, clipping, scaling, encoding, or feature selection only on training folds.

### LendingClub-specific safeguards if the scope changes

- Define whether prediction occurs before lender grading, after grading, or at loan issuance. Grade, interest rate, and installment are only eligible when available at that chosen point; they may incorporate the lender's existing policy.
- Exclude post-outcome fields such as recoveries, cumulative payments, outstanding principal observed later, settlement, hardship, and subsequent payment dates. Audit every remaining field's provenance.
- Do not label current or insufficiently seasoned loans as non-default. Prefer a documented fixed-horizon outcome with adequate follow-up; a mature resolved-loan subset is an alternative with explicit selection bias.
- Report the effect of excluding unresolved loans. Use time-based training/validation/test partitions with outcome windows that do not overlap information available at training time.
- Rejected applicants do not supply repayment outcomes; do not claim performance for all applicants from accepted-loan data.

Historical LendingClub files can update attributes after origination, an issue described in [Cohen et al., 2018](https://journals.sagepub.com/doi/10.1089/big.2018.0092). A feature name alone cannot establish that it was available at the prediction cutoff.

## 3. Model selection and fair comparison

The following are expected trade-offs, not predicted performance rankings.

| Model | Predictive potential | Interpretability | CPU cost / difficulty | Recommendation |
|---|---|---|---|---|
| Regularized logistic regression | Strong linear baseline; misses interactions unless specified | Coefficients describe conditional log-odds associations; scale and collinearity matter | Low / low | Essential baseline; use scaled numeric and encoded categorical inputs |
| Shallow decision tree | Captures rules and interactions; may underfit | Readable path when depth and leaf count are controlled | Low / low | Essential interpretable comparator; depth around 3–5 as an initial search region |
| Random forest | Flexible ensemble; often robust but can need calibration | Ensemble needs explanations; a single member tree does not explain the forest | Moderate / low–moderate | Include as a bagging comparator |
| XGBoost | Strong candidate for nonlinear tabular patterns; tuning can overfit | TreeSHAP support; overall ensemble remains complex | Moderate / moderate | Include as primary boosting comparator |
| LightGBM | Another efficient boosting option; benefits depend on data and configuration | Similar explanation needs to XGBoost | Low–moderate / moderate | Optional fifth model, after the main study works |

Implement logistic regression, shallow tree, random forest, and XGBoost in the six-week plan. Use a constant-probability dummy classifier as a diagnostic baseline as well. For the two-week MVP, use logistic regression and XGBoost only. Do not add both boosting libraries at the expense of explanation validation.

The original [XGBoost paper](https://arxiv.org/abs/1603.02754) and [LightGBM paper](https://proceedings.neurips.cc/paper_files/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html) establish their methods; they do not establish which will perform best on this project's split.

### Primary experiment protocol

1. Audit identity and target semantics before splitting. Freeze one stratified **20% final test set**. If all 30,000 rows remain, this is 6,000 test rows and 24,000 development rows. Recalculate counts after justified exclusions.
2. From the 80% development portion, reserve 20% of that portion as a **policy-validation set**; use the remainder for tuning. With no exclusions, the overall allocation is 64% model development, 16% policy validation, 20% final test.
3. Within model development, use identical stored **five-fold stratified CV partitions** for all model families. Use borrower groups when repeated borrowers exist. Do not invent a chronological split from an ID or from the six history columns: these columns are features, not six independent client cohorts.
4. Fit preprocessing inside each fold. Keep the raw eligible predictor set the same across models. Scaling can differ by model where justified; document it.
5. Use **average precision (AP)** as the primary tuning criterion, ROC-AUC as secondary, and record calibration and runtime. Report the implementation as AP rather than treating all numerical integrations of a precision–recall curve as identical.
6. Use a fixed modest randomized-search budget—initially up to **20 configurations × five folds per model**, with a recorded CPU-time cap. Use fewer configurations for genuinely small search spaces and disclose actual fits and time. Do not search over random seeds for a winning result.
7. Tune regularization and class weights for logistic regression; depth, leaf size and pruning for the tree; depth, leaf size, feature subsampling and tree count for the forest; depth, learning rate, regularization, sampling and tree count for XGBoost. These are proposed search dimensions, not an exhaustive grid.
8. For early stopping, use an inner training-side validation split, never the final test or the scored outer fold. Omitting early stopping and tuning a bounded tree count is acceptable for simplicity.
9. Refit each chosen configuration on model development. If calibration is assessed, fit the calibrator with an internal held-out or cross-validated procedure inside model development. Evaluate the resulting candidates on policy validation, choose the final predictor and threshold there, then freeze them.
10. Evaluate all preregistered frozen comparators together on the final test set at the end. Treat that as one final evaluation stage. Do not use the test winner to revise the dashboard's selected predictor, thresholds, or explanation parameters.

CV results used for tuning are development estimates and can be optimistic. The untouched test set is the main final estimate. Nested CV is optional if a broader methodological comparison is required and time permits; do not present ordinary tuned CV scores as nested-CV results.

Run a small seed-sensitivity check on the strongest two model families during development. Report fold mean and standard deviation descriptively; folds are not independent experimental subjects. For final model differences, use paired test-row bootstrap intervals with the same sampled rows for both predictors, preferably 1,000 resamples. These intervals describe uncertainty conditional on the frozen models and sampled population, not uncertainty across all future retrainings or economic regimes.

## 4. Explainable AI strategy

### What each method contributes

| Method | Research/UI output | Interpretation and limitation |
|---|---|---|
| Logistic coefficients and shallow-tree rules | Coefficient chart and readable path | Intrinsic model structure; neither is causal evidence |
| Global SHAP importance | Mean absolute attribution and beeswarm on a documented sample | Which inputs contribute most to this predictor under the chosen reference distribution; not a universal financial ranking |
| Local SHAP | Waterfall from reference output to one client's output | Signed contributions in explicitly labeled units; small terms combined into “other” |
| LIME | Local surrogate terms for the same positive-class output | Approximation around the client, with fidelity and seed sensitivity reported |
| Permutation importance | Held-out AP decrease with repeated permutation | Effect on measured performance; correlated substitutes can mask each other's importance |
| PDP and ICE | Average response curve and selected individual curves for 2–3 features | Model response under synthetic changes; correlated features can produce unrealistic combinations |
| Contribution/scenario visualizations | Top positive/negative contributions; before/after score | Explains model behavior in a scenario, not a guaranteed real-world outcome |

PDP and ICE have different aggregation levels; the official [scikit-learn documentation](https://scikit-learn.org/stable/modules/partial_dependence.html) explains both. Use distribution rugs and restrict plots to observed training ranges. Use validation data for design iterations; generate frozen final-test summaries only during the final evaluation stage.

### SHAP design

SHAP allocates the difference between a reference output and the explained output across input features. Its foundational source is [Lundberg and Lee, 2017](https://arxiv.org/abs/1705.07874); efficient tree explanations are developed in [Lundberg et al., 2020](https://doi.org/10.1038/s42256-019-0138-9).

Proposed implementation sequence:

1. Use TreeExplainer for supported tree predictors. Record explainer configuration and package versions rather than relying on changing defaults. Use the linear explainer or direct coefficient contributions for the logistic comparator where appropriate.
2. Select a fixed representative **100–200-row training-only background** initially; record its row manifest and seed. Do not balance this background artificially if the intended reference is the observed development population. Study background sensitivity separately.
3. Explain one documented output: preferably positive-class probability where supported. When using raw-margin explanations, label log-odds/raw score explicitly. Do not mix them with probability points.
4. Check that reference output plus signed attributions reconstructs the correct class output, with numerical tolerance appropriate to exact or approximate algorithms. Check class-index alignment and feature ordering.
5. Aggregate one-hot encoded attributions back to original feature names by signed summation. Use identical feature groups across all explanation methods. History variables may also be summarized by family as an additional view, but retain the original-feature results.
6. Precompute global visualizations on a fixed sample, initially 500 clients. Compute individual explanations on demand. Expose sample size and model version in the research dashboard.

**Probability calibration requires special care.** TreeSHAP for the original XGBoost estimator does not automatically explain a later calibrated probability. Assess calibration first. If a calibrated wrapper becomes the selected predictor, use model-agnostic SHAP against that exact full-pipeline probability function for the score displayed to the user. Reduce explanation sample size or compute on demand if needed. TreeSHAP results for the underlying estimator may be retained only as separately labeled analyses of that estimator. LIME must call the same output function as the corresponding SHAP experiment.

The [TreeExplainer documentation](https://shap.readthedocs.io/en/latest/generated/shap.TreeExplainer.html) states that supported output modes and dependence assumptions matter; probability explanations have configuration restrictions. Its “interventional” terminology does not turn observational credit data into a causal model.

### LIME design

LIME fits a simple surrogate around the queried example using sampled perturbations; see [Ribeiro, Singh, and Guestrin, 2016](https://arxiv.org/abs/1602.04938).

- Supply training-derived statistics, original feature names, categorical definitions, and a wrapper for the complete fitted preprocessing/prediction path.
- Begin with 2,000 perturbations and compare a higher budget such as 5,000 on a smaller subset. These are proposed budgets; benchmark them on the team's laptop.
- Explain the default class explicitly. Show the five largest terms, the original model probability, the surrogate probability, and their absolute difference.
- Record kernel width, discretization, feature selection, seed, and weighted local fidelity. Evaluate surrogate error on an additional independently generated local sample, not only its fitting sample.
- Validate sampled categories and ranges. Report how many perturbations are implausible. Do not silently replace LIME's sampler and still claim an unmodified LIME experiment.
- For stability comparisons, map terms to original features. Fix the representation and report ties and near-zero terms. Compare feature rankings and directional agreement; do not interpret raw LIME coefficients as numerically equivalent to SHAP attributions.

### SHAP versus LIME

| Dimension | SHAP | LIME |
|---|---|---|
| Main idea | Additive attribution relative to a reference and a specified feature-removal/dependence interpretation | Locally weighted interpretable approximation |
| Reach | Local values can be aggregated for global summaries | Primarily local; aggregation needs an explicit design |
| Runtime | TreeSHAP is efficient for supported trees; generic SHAP can be expensive | Requires many model evaluations for each local fit |
| Stability | Exact TreeSHAP is deterministic for fixed model, input, background, and settings; changing the background or model can change results | Sampling, kernel width, discretization and local fit can change results |
| Correlated inputs | Attributions depend on the reference and dependence assumptions | Independently perturbed neighborhoods can be unrealistic |
| Reliability check | Output reconstruction; reference sensitivity; input/model sensitivity | Surrogate fidelity, pointwise error, seed/configuration sensitivity |
| Best role here | Primary explanation framework | Comparative local method and stability experiment |

Do not announce that SHAP is universally more faithful, faster, or more stable. Measure the specific implementations. Determinism under fixed settings is not evidence of robustness to different inputs or reference populations.

### Predictive explanations versus causal explanations

Appropriate language: “This recorded repayment-history value contributes positively to this model's estimated default score relative to the selected reference.”

Inappropriate language: “Changing this attribute will prevent default.” Observational associations, SHAP values, LIME weights, PDPs, and slider experiments do not identify intervention effects. A what-if change may also create a borrower profile that never occurred in the data. Causal analysis would require a separate causal design and stronger assumptions.

## 5. System architecture and technology stack

### Recommended stack

| Layer | Choice | Reason |
|---|---|---|
| Language/runtime | Python with a pinned, tested compatible environment | One environment for research and application |
| Data handling | Pandas, NumPy; XLS reader only if required by the acquired format | Familiar tabular workflow |
| Modeling/evaluation | Scikit-learn and XGBoost | Preprocessing pipelines, baseline estimators, metrics and tuning |
| Optional model | LightGBM | Add only if the core comparison is complete |
| Explanation | SHAP and LIME | Main research focus |
| Interface | Streamlit | Small Python team can deliver interactive research screens |
| Charts | Matplotlib for report figures; Plotly where interaction adds value | Exportable plots plus useful dashboard interaction |
| Persistence | Local versioned model bundle; CSV/JSON metrics; Parquet or CSV intermediate data | Sufficient for a single-user demonstration |
| Reproducibility | Git, environment lockfile, fixed split manifests, configuration files | Traceable experiments without extra infrastructure |

A separate REST backend, React frontend, database, cloud training service, and experiment-tracking server are unnecessary for the proposed scope. Reconsider an API only if another client must consume predictions; reconsider a database only if durable multi-user history becomes an explicit requirement. Do not store entered borrower records by default.

### Architecture diagram

```mermaid
flowchart TD
    A[Public dataset and license] --> B[Immutable raw data and dataset card]
    B --> C[Target audit, feature allowlist, split manifest]
    C --> D[Training-only preprocessing and CV tuning]
    D --> E[Calibration assessment and policy validation]
    E --> F[Frozen predictor bundle and metadata]
    F --> G[Final test evaluation and research tables]
    F --> H[Explanation adapter and training background]
    H --> I[Cached global plots and stability study]
    J[Streamlit: sample client or validated form] --> K[Schema and plausibility validation]
    K --> F
    F --> L[Probability and research risk band]
    K --> H
    H --> M[SHAP and optional LIME explanation]
    G --> N[Performance screen]
    I --> O[Global explanation screen]
    L --> P[Client result and export]
    M --> P
```

Training occurs offline. The app loads a frozen bundle; it does not retrain on every interaction. Treat the model, preprocessing, calibration if any, thresholds, eligible schema, explainer settings, background manifest, and software versions as one versioned release.

### Input-to-output flow

1. Select a de-identified example or enter fields that actually exist in the dataset. Do not invent salary, requested installment-loan amount, or employment inputs for the Taiwan model.
2. Validate types, required history, units, supported categories, and plausibility. Flag out-of-range values; do not silently clamp them or fill every unknown field with an average.
3. Apply the saved preprocessing pipeline and obtain the selected predictor's positive-class probability.
4. Apply a frozen experimental threshold and, if used, documented score bands. Label the display “research estimate” with its outcome horizon and dataset context.
5. Generate the matching explanation using the same predictor release and feature representation.
6. Render the score, contributions, explanation method/configuration, and optional scenario comparison.
7. Export a compact report with model version, input snapshot, probability, threshold, explanation units, and limitations. Keep export client-side/in-memory where practical.

For a 23-predictor schema, a prefilled sample-client mode is more usable than requiring 23 manual entries at every demonstration. Keep advanced history fields in an expandable section and explain which are necessary.

### Proposed folder structure

This is a design outline only; these implementation folders and modules have not been created.

```text
project/
  README.md
  PROJECT_BLUEPRINT.md
  environment-lockfile
  configs/                 # approved schema, split, tuning and explanation settings
  data/
    raw/                   # immutable source; attribution and checksum
    interim/
    processed/
    manifests/             # split IDs and background IDs
  notebooks/               # EDA and exploratory figures only
  src/
    data/                  # schema, validation, feature definitions
    modeling/              # training, tuning, calibration, evaluation
    explainability/        # SHAP/LIME adapters and stability analysis
    reporting/             # tables and export assembly
  app/                     # Streamlit entry and small page modules
  artifacts/
    model-release/         # fitted pipeline, metadata, thresholds
    explanations/          # frozen summaries with provenance
  results/                 # development and final-test outputs kept distinct
  tests/                   # leakage, schema and prediction/explanation integrity
  docs/                    # synopsis, SRS, dataset/model cards, report, demo guide
```

Keep business logic outside Streamlit pages and keep notebook experiments from becoming a second independent inference implementation. Exclude large/raw data from Git when needed; retain retrieval instructions, checksums and permissions.

## 6. Functional requirements and priorities

| Feature | Priority | Acceptance criterion |
|---|---|---|
| Single-client probability prediction | MVP | Valid supported input produces the same probability as offline inference |
| Probability-based risk score | MVP | Score is 0–1 or 0–100 with clear orientation, outcome horizon, and model version |
| Research risk classification | MVP | Frozen threshold/band definitions are visible and reproducible |
| Local SHAP explanation | MVP | Correct class, names and units; reconstruction check passes within documented tolerance |
| Global explanation/importance | MVP | SHAP summary and repeated permutation importance use documented samples |
| Multiple-model comparison | MVP | At least two models for accelerated plan; four for six-week plan |
| Performance dashboard | MVP | AP, ROC-AUC, Brier, calibration, confusion matrix and threshold metrics available |
| Input checks and example-client mode | MVP | Invalid categories and missing required history produce useful messages |
| LIME local explanations | Recommended; required for the six-week research study | On-demand explanation with fidelity, pointwise error and repeatability metadata |
| Explanation stability analysis | Recommended; required main contribution in six-week plan | Prespecified repeated-run results and timing distributions |
| PDP/ICE views | Recommended | 2–3 features; observed-range display and correlation caveat |
| What-if analysis | Recommended | Before/after probability and changed values; invalid profiles flagged; no causal wording |
| Exportable prediction report | Recommended | CSV/JSON plus a printable view with score and explanation metadata |
| Descriptive fairness view | Recommended | Group supports and outcome counts shown alongside disparities and uncertainty |
| PDF report generation | Optional | Add only after the printable report works |
| Second-dataset replication | Optional | Independently trained model and clearly separate task/metrics |
| Counterfactual optimization, SHAP interactions, formal user study | Advanced | Requires extra time and a dedicated validation plan |

Start with one binary threshold. If three risk bands are desired, define lower and upper cutoffs on policy validation and freeze them; call them experimental score bands, not bank-approved risk grades. Do not present the probability score as a commercial bureau score.

## 7. Evaluation and research methodology

### Predictive and probability metrics

Use **default = positive class** consistently across every chart and explanation.

| Metric | Purpose and reporting rule |
|---|---|
| Precision | Of clients flagged, how many have the positive outcome? Report default-class precision. |
| Recall/sensitivity | Of clients with the positive outcome, how many are flagged? Pair with precision and FPR. |
| F1 | Precision–recall summary at the frozen threshold; also report class supports and optionally macro-F1. |
| ROC-AUC | Ranking quality across thresholds; include uncertainty and avoid using it alone. |
| AP / precision–recall curve | Primary imbalance-sensitive ranking measure; show test-set prevalence as context. |
| Confusion matrix | Counts and row-normalized percentages at threshold 0.5 and the selected threshold. |
| Balanced accuracy | Average sensitivity and specificity; useful alongside prevalence-dependent metrics. |
| Calibration curve | Compare predicted probability bins with observed outcome frequencies; show bin counts. |
| Brier score | Mean squared probability error, lower is better. It reflects more than calibration alone. |
| Runtime | Training time, prediction time, per-client explanation median/p95, sample size and CPU specification. |

A constant probability equal to training prevalence supplies a meaningful probability baseline. A majority-class classifier supplies a classification baseline. Neither validates the model's suitability merely because it is beaten.

### Class imbalance

Preserve observed prevalence in validation and test sets. First compare unweighted training with class-weighted alternatives within CV. Record any XGBoost positive-class weighting as a training choice. Class weighting can affect calibration, so assess the resulting probabilities rather than assuming they remain population probabilities.

Do not combine weighting and resampling by default. If imbalance remains problematic, evaluate a resampling ablation inside training folds only. Vanilla SMOTE can create invalid interpolations in mixed categorical data; a categorical-aware approach requires proper encoding and validation. Never oversample before splitting or modify validation/test prevalence to make results look balanced.

### Leakage prevention

Maintain a feature-availability table with “known by cutoff?”, rationale, and source. Store split assignments before data-driven transformations. Fit encoders, imputers, outlier caps, feature selection, samplers and calibrators only within their permitted training partitions. Use the same saved transformations at inference. These safeguards follow [scikit-learn's leakage guidance](https://scikit-learn.org/stable/common_pitfalls).

Include future implementation integrity checks for target/ID exclusion, disjoint splits, preprocessing fit boundaries, class orientation, calibration/explanation output consistency, deterministic replay of stored examples, and clean-environment loading. These are more valuable than many tests that repeat trivial implementation details.

### Calibration and threshold policy

Assess uncalibrated probabilities first. Compare a sigmoid calibration candidate with the uncalibrated predictor using policy-validation Brier and reliability plots; isotonic calibration is optional if sample size and overfitting checks support it. Fitting calibration must use predictions from examples not used to fit the corresponding base estimator; the official [calibration guide](https://scikit-learn.org/stable/modules/calibration) describes cross-validated approaches.

Proposed primary threshold rule: maximize default-class F1 on policy validation, with a deterministic tie-break specified in advance. Additionally show precision and flagging rate at a prespecified target recall, for example 0.70, clearly labeled an academic scenario rather than a business requirement. Do not invent monetary loss costs without evidence.

For a later cost-based study, minimize C_FN × FN + C_FP × FP on validation using justified or explicitly hypothetical costs. Report sensitivity to the assumed cost ratio. Threshold selection is separate from probability estimation; see the [official threshold-tuning example](https://scikit-learn.org/stable/auto_examples/model_selection/plot_tuned_decision_threshold.html).

After calibration/threshold selection, freeze the inference bundle. Do not refit on the policy-validation set without a new calibration and threshold procedure: doing so changes the probability function to which the chosen threshold and explanations apply.

### Fairness and bias assessment

Use only demographic variables actually supplied by the data and describe their documented categories accurately. Proposed primary model excludes the recorded sex field and uses it for a descriptive audit; an inclusion/exclusion ablation is optional. Exclusion does not eliminate proxy bias. Age may remain an input, but report its role and use predefined age bands for audit rather than searching for groups with the largest apparent disparity.

For each sufficiently supported group, report total count, positive/negative outcome counts, outcome prevalence, recall/TPR, FPR, precision, Brier score and calibration. Use the same frozen predictor and threshold for the primary comparison. Show absolute group differences with bootstrap intervals. As a proposed reporting rule, suppress formal rate comparisons with fewer than 30 positive or 30 negative examples; show support and state uncertainty instead. This is a practical guard, not a guarantee of adequate statistical power.

Do not infer absent race/caste attributes, certify legal compliance, or call the model fair because one metric is close across groups. Selection bias, historical labels, missing demographics, proxies and changing populations limit the analysis. Group parity, calibration and error-rate goals can conflict, so report them separately rather than optimizing an unexplained fairness score.

### Research questions and measurable hypotheses

All hypotheses are prospective; none is assumed to be true.

| Question | Proposed hypothesis | Measurement |
|---|---|---|
| Does boosting improve ranking over an interpretable baseline? | H1: XGBoost has higher AP than logistic regression under the frozen protocol. | Paired AP difference and 95% bootstrap interval; also show Brier and runtime. |
| How repeatable are local explanations? | H2: Fixed-configuration TreeSHAP has greater repeated-run top-five agreement than sampled LIME. | Paired client-level Jaccard distributions. Interpret as determinism versus sampling variability, not universal superiority. |
| Does more LIME sampling improve reliability? | H3: 5,000 perturbations improve stability/fidelity over 2,000 at a runtime cost. | Within-client stability and independent-neighborhood error versus latency. |
| Are conclusions robust to SHAP reference choice? | H4: Resampling the training background changes some individual top-five rankings. | Background-seed sensitivity, rank agreement and directional agreement. |
| Is an interpretable model competitive? | H5: Logistic AP is within an absolute 0.02 of the best development-selected model. | Prespecified practical margin and paired difference interval; no equivalence claim if interval is inconclusive. |

Fairness comparisons can remain exploratory to avoid overstating small-group evidence or multiplying confirmatory claims.

## 8. Main research contribution: explanation stability and cost

### Candidate contributions, ranked for this project

“Originality” below means distinctiveness for an undergraduate project, not a claim of a new scientific method. Extra hours overlap with the roadmap's research budget and are not additive commitments.

| Rank | Contribution | Originality | Difficulty | Research value | Estimated effort |
|---|---|---|---|---|---|
| 1 | SHAP/LIME stability, fidelity and latency under controlled settings | Medium | Medium | High | 25–40 person-hours |
| 2 | Performance–interpretability comparison with a practical AP margin | Low–medium | Low–medium | High | 15–25 hours |
| 3 | SHAP background/correlated-feature sensitivity | Medium | Medium | High | 20–35 hours |
| 4 | Descriptive subgroup error/calibration audit and feature ablation | Medium | Medium | High if supports are adequate | 20–35 hours |
| 5 | Replication on a second credit benchmark | Low–medium | Medium | Medium–high | 20–40 hours |

**Choose contribution 1.** It extends the project from “train a model and draw SHAP plots” to an evaluation of whether repeated explanations tell a consistent story and what that consistency costs. The motivation is supported by [Alvarez-Melis and Jaakkola, 2018](https://arxiv.org/abs/1806.08049), which studies robustness of interpretability methods. This project should claim a reproducible empirical credit-risk study, not the invention of SHAP, LIME, or stability metrics.

### Controlled experiment

1. **Freeze the predictor first.** Use the selected boosting estimator's positive-class output for the primary tree-versus-LIME experiment. If deployment selects a calibrated wrapper, label this as a base-estimator experiment and add a smaller matching-output check using generic SHAP for the wrapper. Do not conflate the two.
2. Use a fixed **120-client development explanation cohort**, sampled from policy validation across predicted-score ranges without selecting only attractive examples. It may include both correct and incorrect cases for descriptive reporting; do not rebalance the headline population summary without weighting/labeling it.
3. For LIME, explain each client with **10 random seeds** at the initial sample budget while keeping the model, feature representation, kernel and discretization fixed. If runtime is excessive, reduce to 60 clients before reducing repeat count, and document the amendment before inspecting the final results.
4. For TreeSHAP, repeat an identical configuration as a deterministic control. Separately resample five training backgrounds of equal size. Label this second experiment **reference sensitivity**; it is not random-seed variability of an unchanged explainer.
5. Rank original features by absolute attribution or the documented analogous LIME term strength. Report top-k **Jaccard overlap** for k = 3, 5, and 10; use k = 5 as the prespecified primary value. Resolve exact ties deterministically and flag explanations dominated by nearly zero contributions.
6. Also report rank agreement, sign agreement for shared non-negligible features, and LIME fidelity/pointwise error. Explain that SHAP reconstruction and LIME neighborhood fidelity are different properties, not a shared universal fidelity score.
7. Summarize all repeated comparisons **within each client** before aggregating across clients. Do not treat the many pairwise comparisons for one client as independent samples. Bootstrap clients for uncertainty intervals.
8. Time warm and first-run behavior separately; record median and p95 latency, perturbation/background sizes, processor, memory and versions. Cache only where the timing protocol explicitly allows it.
9. Repeat the 2,000-versus-5,000 LIME budget comparison on a smaller cohort, such as 30 clients, to measure cost–reliability trade-offs.
10. Freeze the protocol after development. A smaller final-test replication can then be run during the final evaluation stage, with no method changes afterward. If it cannot fit the budget, clearly state that stability results are development-cohort results while predictive results use the final test.

### Separate optional input-robustness experiment

Small changes to input values test a different question from repeated explanations of the same input. If time permits, perturb mutable numeric inputs within training-supported ranges, preserve categories/history constraints, and report both probability change and explanation change. Analyze near-constant-score cases separately, for example absolute probability change below 0.02. Explain this cutoff as a proposed sensitivity setting. Do not alter sensitive attributes and describe that as actionable recourse, or assume plausible-looking perturbations are causal interventions.

## 9. Six-week implementation roadmap

Budget assumption: three students × about 15 hours/week × six weeks = **270 person-hours**. Estimated productive work is 240 hours with 30 hours reserved for troubleshooting. Calendar feasibility depends on parallel work, not merely the total hours.

| Week | Development objectives and technical tasks | Research activities and deliverables | Dependencies, risks, and completion gate |
|---|---|---|---|
| **1 — Define and audit** | Acquire permitted dataset after plan approval; freeze target/cutoff; audit schema, codes and duplicate handling; define data contract and partitions; set up reproducible environment. | Read dataset and baseline/XAI papers; produce synopsis, dataset card, literature matrix, initial SRS, leakage allowlist and split manifest. | Depends on supervisor accepting credit-card scope. Main risks: access and ambiguous codes. **Done:** every input has a definition/availability rationale; class counts verified; test IDs locked. |
| **2 — Establish baselines** | Build preprocessing pipelines and dummy/logistic/tree baselines; run shared CV; create offline results schema and initial dashboard scaffold using frozen example outputs. | Document primary metric, threshold/calibration protocol and tuning budgets; produce EDA and baseline table. | Depends on Week 1 contract. Risks: accidental full-data preprocessing, target direction errors. **Done:** baseline experiments rerun from the manifest; no test-driven design. |
| **3 — Compare ensembles** | Train/tune random forest and XGBoost; assess probability calibration; select candidate predictor and threshold on policy validation; freeze model bundle. | Produce four-model development comparison, calibration plots, runtime log and model card draft. | Depends on stable pipeline. Risks: tuning sprawl, overfitting, package mismatches. **Done:** chosen predictor and threshold justified; explanations will call the correct output function. |
| **4 — Explain and measure** | Add TreeSHAP/appropriate generic SHAP, local waterfall, global summaries and LIME; execute repeated explanations; create permutation importance and selected PDP/ICE. | Produce stability/fidelity/latency tables, protocol log, reference-sensitivity analysis and explanation limitations. | Depends on frozen predictor and metadata. Risks: slow LIME, wrong class/output units, invalid perturbations. **Done:** output-reconstruction checks pass; repeated results can be reproduced; local fidelity is visible. |
| **5 — Integrate and audit** | Complete Streamlit inputs, comparison/performance screens, sample mode, exports and constrained what-if view; perform subgroup analysis and integration checks. | Freeze final experiment settings; finish SRS, architecture and methodology drafts; collect report figures. | Depends on model and explanation interfaces. Risks: stale cached outputs, invalid forms, small subgroup supports. **Done:** end-to-end replay matches offline results; exports carry provenance; feature scope is frozen. |
| **6 — Final evaluation and delivery** | Run one frozen final-test evaluation stage and any preregistered stability replication; check clean-environment reproduction; fix presentation/integration defects without test-driven model retuning. | Complete final report, result tables, limitations, slides, demonstration script and backup recording; rehearse questions. | Depends on Week 5 freeze. Risk: late scope growth. **Done:** evidence traces to configuration and artifacts; clean startup works; no invented or selectively omitted results. |

### Component effort estimates

These are team person-hours, not elapsed training times.

| Component | Person-hours |
|---|---:|
| Scope, literature review, synopsis and SRS | 25 |
| Acquisition, dataset card, EDA and leakage audit | 30 |
| Preprocessing, split manifests and baselines | 25 |
| Model comparison, calibration and thresholds | 35 |
| SHAP/LIME integration and stability study | 45 |
| Dashboard, validation, what-if view and exports | 30 |
| Fairness, integrity checks and reproduction | 20 |
| Final report, slides and demonstration | 30 |
| Contingency | 30 |
| **Total** | **270** |

### Parallel team work

- **Student A — Data and modeling:** schema, availability audit, preprocessing, split manifests and model comparison.
- **Student B — Explainability and research:** literature matrix, explainer adapters, stability/fidelity/latency experiments and subgroup analysis.
- **Student C — Application and documentation:** Streamlit screens, input contract checks, exports, SRS, diagrams and demonstration.

All three should review the target definition and split policy. Student C can build around a documented sample-output contract while modeling proceeds. Student B can prepare the experiment protocol before the final predictor exists. Research runs depend on a frozen model; dashboard wiring depends on stable schema/metadata. Integrate twice weekly and assign one owner to the final bundle to prevent incompatible versions.

### Accelerated two-week MVP

Assume **three students × 20 hours/week × two weeks = 120 person-hours**. This delivers a demonstrable MVP, not the full six-week research package.

| Days | Tasks | Deliverable and completion gate |
|---|---|---|
| 1–2 | Confirm scope, acquire/audit data, document target and eligible schema, freeze splits and source attribution. | Dataset card, input contract, locked test IDs. |
| 3–4 | Logistic and XGBoost pipelines; small three-fold randomized search with about 8–10 configurations; class-weight comparison. | Reproducible two-model development comparison. |
| 5–6 | Assess calibration, select threshold on policy validation, freeze predictor; implement matching SHAP output and basic global plots. | Frozen bundle with verified class/units and reconstruction checks. |
| 7–8 | Integrate sample/input form, probability, explanation and performance dashboard; printable or CSV/JSON export. | End-to-end demonstration matching offline inference. |
| 9 | Limited LIME demonstration and small repeatability pilot if budget permits; integrity checks and final frozen test evaluation. | Honest results table, calibration plot, recorded limitations. |
| 10 | Reproduction check, short report/slides, demonstration rehearsal and backup screenshots. | Working MVP, startup guide, evidence-backed presentation. |

Omit LightGBM, a second dataset, counterfactual optimization, custom PDF generation and a full stability benchmark from the accelerated scope. The limited stability pilot must be labeled exploratory. Keep leak prevention, honest probability evaluation and explanation/output consistency even under the shorter timetable.

## 10. Challenges, risks, and mitigations

| Risk | Why it matters | Practical mitigation |
|---|---|---|
| Missing or ambiguous values | Wrong semantics can dominate training and explanations | Source dictionary, category audit, explicit unknown policy and training-only preprocessing |
| Imbalanced outcomes | Accuracy can conceal poor default recall | AP, class-specific precision/recall, weighting comparison and fixed validation threshold |
| Post-outcome leakage | Produces impressive but invalid results | Availability allowlist and cutoff audit; remove future payments/status updates |
| Overfitting and test reuse | Inflates reported performance | Small preregistered search budget, isolated test, regularization, transparent development/final separation |
| SHAP/LIME overhead | Can make experiments and dashboard unusable | Pilot timing, sampled global summaries, on-demand LIME, cache keyed by model/config/input |
| Calibrated score/explanation mismatch | A plausible plot may explain a different score | Explain the exact wrapper or explicitly label separate base-model analyses |
| Correlated financial histories | Rankings can shift among substitute variables | Disclose assumptions; reference-sensitivity analysis; original-feature and optional family summaries |
| Unstable or low-fidelity explanations | A persuasive explanation may not describe local behavior reliably | Repeated seeds, pointwise error, independent-neighborhood fidelity and latency reporting |
| Bias and small subgroup samples | Uncertain disparities may be mistaken for fairness evidence | Supports, uncertainty, predefined groups, descriptive conclusions and proxy-bias discussion |
| Integration/caching errors | UI might use outdated model or feature order | Single versioned bundle, schema checks, release-aware cache keys, stored-example replay |
| Generalization and historical data | A random holdout is not future or geographic validation | Limit claims to this dataset; optional later external/time-based validation with suitable data |
| Implausible what-if profiles | Slider movement may break financial relationships | Constrain supported values, flag questionable combinations, avoid causal advice |
| Schedule growth | Extra screens can displace core research | Freeze MVP by Week 3, feature freeze in Week 5, retain contingency |

Prefer a simpler model if its predictive performance is practically comparable and its behavior easier to inspect. Treat performance versus interpretability as an empirical question rather than assuming a necessary trade-off.

## 11. Academic deliverables and evaluation strategy

| Deliverable | Recommended contents |
|---|---|
| **Project synopsis** | Motivation, exact task/cutoff, problem statement, dataset choice and scope boundary, objectives, proposed methods, contribution, feasibility, timeline and references. |
| **Literature review** | Credit-scoring baselines; interpretable versus post-hoc models; SHAP and LIME; calibration and imbalance; explanation robustness; unresolved limitations motivating this experiment. Use a paper comparison matrix. |
| **SRS** | Actors, input schema, functional requirements and priorities, result/export contract, research-only scope, error cases, reproducibility and proposed performance/usability requirements. |
| **System architecture** | Offline training versus online inference, data-flow diagram, predictor/explainer boundaries, artifact versioning, cache and storage decisions. |
| **Research methodology** | Outcome and unit, feature eligibility, split/CV scheme, tuning budget, calibration/threshold selection, explanation configurations, stability protocol, metrics, uncertainty and subgroup plan. |
| **Experimental results** | Dummy and four-model results, AP/ROC, calibration and Brier, threshold confusion matrices, explanation examples, stability/fidelity/latency distributions and subgroup supports. Keep development and test results distinct. |
| **Final report** | Abstract; introduction; literature; requirements; data and methods; architecture; implementation; experiments; discussion; threats to validity/ethics; conclusion and future work; references; reproducibility appendix. |
| **Presentation** | Roughly 12–15 slides: problem/task, dataset, literature gap, methodology, architecture, comparison, calibration, one explanation, stability finding, limitations, demo and conclusion. |
| **Live demonstration** | Load a stored client, show probability and explanations, compare another model, change a valid financial input, inspect calibration/stability results, export a report. Include an incorrect prediction example. |

### Technical depth and originality during evaluation

Show a feature deliberately excluded for leakage and explain the cutoff. Reconstruct an output from SHAP's baseline and contributions in the displayed units. Demonstrate that a different threshold changes classifications without changing the underlying probabilities. Compare two LIME seeds for one client and discuss fidelity. Show a small or inconclusive improvement over logistic regression honestly. Explain why a demographic field's exclusion does not prove fairness.

The strongest originality claim is the combined controlled experiment, reproducible evaluation and explanation reliability evidence on a clearly defined task. A polished dashboard demonstrates integration; it does not by itself establish research novelty.

### Literature starting set: verified sources

The following identities and links were verified. This is a starting set, not an exhaustive systematic review or a claim that all full texts were accessible.

| Source | Why read it |
|---|---|
| Yeh, I.-C., and Lien, C.-H. (2009), *The comparisons of data mining techniques for the predictive accuracy of probability of default of credit card clients*. Expert Systems with Applications, 36, 2473–2480. [Dataset page with paper identity](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients); DOI: 10.1016/j.eswa.2007.12.020. | Original dataset context and emphasis on probability prediction; do not import its reported model ranking as a project result. |
| Lessmann, S., Baesens, B., Seow, H.-V., and Thomas, L. C. (2015), *Benchmarking state-of-the-art classification algorithms for credit scoring: An update of research*. European Journal of Operational Research, 247(1), 124–136. [Publisher](https://doi.org/10.1016/j.ejor.2015.05.030). | Credit-scoring comparison design and metrics. |
| Ribeiro, M. T., Singh, S., and Guestrin, C. (2016), *“Why Should I Trust You?”: Explaining the Predictions of Any Classifier*. [Author paper/preprint](https://arxiv.org/abs/1602.04938). | LIME motivation and local surrogate method. |
| Lundberg, S. M., and Lee, S.-I. (2017), *A Unified Approach to Interpreting Model Predictions*. NeurIPS. [Paper](https://arxiv.org/abs/1705.07874). | SHAP formulation and attribution properties. |
| Lundberg, S. M., et al. (2020), *From local explanations to global understanding with explainable AI for trees*. Nature Machine Intelligence, 2, 56–67. [Publisher](https://doi.org/10.1038/s42256-019-0138-9). | Tree explanations and local-to-global analysis. |
| Rudin, C. (2019), *Stop explaining black box machine learning models for high stakes decisions and use interpretable models instead*. Nature Machine Intelligence, 1, 206–215. [Publisher](https://www.nature.com/articles/s42256-019-0048-x). | Why interpretable baselines and limits of post-hoc explanation matter. |
| Alvarez-Melis, D., and Jaakkola, T. S. (2018), *On the Robustness of Interpretability Methods*. WHI/ICML workshop paper. [Preprint](https://arxiv.org/abs/1806.08049). | Motivation for stability and robustness evaluation. |
| Slack, D., Hilgard, S., Jia, E., Singh, S., and Lakkaraju, H. (2020; preprint 2019), *Fooling LIME and SHAP: Adversarial Attacks on Post hoc Explanation Methods*. [Paper](https://arxiv.org/abs/1911.02508). | Shows a concrete failure mode of perturbation-based post-hoc explanations; do not generalize the adversarial result to every explainer/configuration. |
| Chen, T., and Guestrin, C. (2016), *XGBoost: A Scalable Tree Boosting System*. [Paper](https://arxiv.org/abs/1603.02754). | Boosting comparator and computational choices. |
| Ke, G., et al. (2017), *LightGBM: A Highly Efficient Gradient Boosting Decision Tree*. NeurIPS. [Proceedings](https://proceedings.neurips.cc/paper_files/paper/2017/hash/6449f44a102fde848669bdd9eb6b76fa-Abstract.html). | Optional alternative boosting method. |

For each paper, record dataset/task, prediction cutoff, split design, leakage controls, models, metrics, explanation method, limitations and which project decision it informs. Before writing the final literature review, extend this foundation with a targeted search for recent credit-risk explanation-stability studies; document search terms and inclusion criteria rather than claiming novelty from this initial set alone.

## 12. Final decisions and first five actions

| Decision | Recommendation |
|---|---|
| **1. Dataset** | UCI Default of Credit Card Clients; explicitly frame it as credit-card default. South German Credit is optional replication. |
| **2. Stack** | Python, Pandas/NumPy, scikit-learn, XGBoost, SHAP/LIME, Streamlit, Matplotlib/Plotly and local versioned artifacts. |
| **3. Models** | Dummy baseline plus logistic regression, shallow tree, random forest and XGBoost. LightGBM only if time remains. |
| **4. Explainability** | SHAP first; LIME as a measured local comparator; permutation importance; selected PDP/ICE and intrinsic baseline explanations. |
| **5. Essential features** | Validated example/input flow, probability and research risk band, local/global explanations, model/performance comparison and reproducible outputs. |
| **6. Architecture** | Offline research/training; one frozen prediction bundle; one Streamlit application. |
| **7. Timeline** | Six weeks at 270 team person-hours; two-week MVP at about 120 team person-hours with reduced research scope. |
| **8. Contribution** | Controlled explanation stability, fidelity and latency comparison with explicit reference sensitivity. |
| **9. Outcomes** | Working research prototype, honest comparative results, explanation reliability evidence, report/slides and a reproducible demonstration. |
| **10. First steps** | Follow the five actions below after explicit approval of this plan. |

1. Confirm the task and credit-card scope with the supervisor; freeze the outcome horizon and what is known at the observation cutoff.
2. Acquire the official permitted dataset and record its attribution, checksum, dictionary, exact class counts, exclusions and eligible features.
3. Write a short experiment protocol covering splits, primary metric, tuning budget, calibration, thresholds and the stability study before training.
4. Assign data/model, XAI/research and application/documentation ownership; establish the shared input/output contract and environment.
5. Implement the dummy and logistic baselines first, then add XGBoost; establish credible evaluation before building elaborate dashboard features.

**Approval boundary:** This document completes research and planning only. No implementation code, training pipelines, application, or dataset processing has been generated. Implementation should begin only after the user explicitly approves the plan.
