---
version: 1
slug: "app-streamlit-app-py"
primary_target: "app/streamlit_app.py"
related_targets: []
---

# Surface brief: Credit Default XAI dashboard (Streamlit)

Mode: Operate (working research dashboard; projected demo + evaluator laptops). Light theme, laptop-first; narrow screens stack cleanly.

Audience/job: evaluators first. They must follow problem → data → frozen protocol → results → explanations → reliability within one session and trace every number to a saved artifact.

Structure (user-confirmed, four views via st.navigation with URLs):
- §1 Dataset & Methodology: purpose, scope, data audit, splits, protocol, limitations.
- §2 Analyze Client: example/edited client, validated form, probability vs threshold, SHAP waterfall, on-demand LIME, what-if comparison, JSON/HTML report.
- §3 Model Performance: dev CV / policy validation / final test kept separate; ROC, PR, calibration, confusion matrices, subgroup audit.
- §4 Explainability Lab: global SHAP, permutation, PDP/ICE, interpretable baselines, explanation-reliability pilot.

Anything not yet wired to a saved artifact is labelled "Awaiting integration".

## Direction contract

THESIS: A working paper you can operate. Every chart and table is a numbered Figure or Table whose caption states sample, units, check and source artifact. Refuses the default Streamlit metric-card dashboard with captionless charts.

OWN-WORLD: White paper ground, near-black ink #1A1D21, journal-cover teal #123B3A rail, secondary panel #F4F6F5. Default class burnt orange #C2410C, no-default blue #2B6CB0 (colour-blind safe). Teal #1E6F6A for selection and stamps. One workhorse sans (Source Sans 3), tabular figures. Section numbers §1–§4 in teal.

STORY: The evaluator sees the scope, reads the frozen protocol, analyses a held-out client whose output is explained to the decimal, checks performance per partition, then sees how much the explanations themselves wobble.

FIRST VIEWPORT: Teal rail with §-numbered pages. Analyze Client shows the inputs panel left (example selector, key fields, Sep→Apr status cells, validity line). On the right: the 64px probability, a 0–100 scale with a dashed threshold tick and the client's dot, the flag verdict, and Figure 2.1 waterfall with its provenance caption. A FROZEN stamp sits beside the title.

FORM: candidate 7 of 7 (working paper; IMPECCABLE'S PICK was trial report). seed:8a1b897dcbcc9173. Raises: one family; permanent protocol stamps; fixed shared axes for comparable figures; fixed status column; fixed what-if columns; active result is the only full-contrast block.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
