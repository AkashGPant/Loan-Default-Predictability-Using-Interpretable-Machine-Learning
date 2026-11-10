# CreditLens demonstration (8–10 minutes)
Start the API and frontend using README.md. Open http://127.0.0.1:5173.

1. **Scope (30 seconds).** Historical Taiwanese credit-card clients, April–September 2005,
   next-month default. This is a research estimate, not a loan-approval tool.
2. **Analyze (2 minutes).** Load Example 10, retain XGBoost, click Analyze client.
   Explain positive class, probability, frozen threshold, three leading factors, SHAP reference,
   contribution signs and reconstruction check.
3. **Local fidelity (1 minute).** Request LIME. Compare model and surrogate scores, pointwise
   difference and local R². A stable explanation can still be unfaithful.
4. **Scenario (1 minute).** Enter What-if scenario, change credit limit or repayment history,
   Apply Changes, compare original/scenario probabilities and changed fields. Reset.
   State that model sensitivity is not a causal intervention result.
5. **Model comparison (1 minute).** Switch predictor, then open Model Performance.
   Inspect final-test and policy-validation partitions, metrics, confusion matrix and calibration.
   Development CV selected the v1.1 default; final-test values were not used to retune models.
6. **Explainability Lab (2 minutes).** Identify the saved global study as Random Forest v1.0.
   Inspect SHAP, repeated permutation importance and PDP/ICE. Explain the LIME seed experiment,
   fixed TreeSHAP control and separately measured reference-sample sensitivity.
7. **Methodology (1 minute).** Show UCI source, checksum, split counts, excluded sex/ID/target
   and limitations. Explain that existing final-test evidence predates this migration.
8. **Exports (30 seconds).** Return to Analyze Client, analyze if stale, download JSON and CSV,
   then Print report (or Save as PDF).

Likely questions: Why AP? How is leakage prevented? Why no calibration wrapper? Why does
excluding sex not establish fairness? Why does a new interface not create a new untouched test?
Use Dataset & Methodology and the preserved original study documents to answer.
