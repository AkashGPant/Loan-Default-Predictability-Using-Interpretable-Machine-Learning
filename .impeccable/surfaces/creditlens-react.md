---
version: 1
slug: "creditlens-react"
primary_target: "frontend/src/App.tsx"
related_targets:
  - "frontend/src/style.css"
  - "frontend/src/Evidence.tsx"
  - "frontend/src/shared.tsx"
---

# Surface brief: CreditLens React research workspace

Mode: Operate. Desktop-first analytical web application with responsive, collapsible navigation. Path: code-led; no approved visual comp. Authority: the user's explicit React/FastAPI replacement and pinned visual palette in `docs/IMPLEMENTATION_BRIEF.txt`. This supersedes the Streamlit surface contract for the primary application; the old file remains historical.

Audience/job: evaluators and students must follow client profile → estimated risk → explanation → research evidence, with every result bounded by its model, partition and research scope.

## Direction contract

THESIS: Make an individual estimate inspectable immediately, with its explanation beside the inputs and supporting research one route away.

OWN-WORLD: Warm neutral background, white content surfaces, pale green-gray rail, charcoal-green text, restrained deep teal actions. Orange raises and blue lowers contributions, supported by signs and labels. Source Sans 3 is bundled locally with tabular numerals. Exact tokens and breakpoints live in DESIGN.md and its sidecar.

STORY: Open Analyze Client; choose an actual de-identified example and frozen model; inspect or edit chronological history; request an estimate; inspect SHAP and optional LIME; compare a what-if profile; inspect performance, saved global explanations and methodology.

FIRST VIEWPORT: The pale navigation rail names all four routes. Analyze Client leads with its task heading and research scope, then example/model selectors. The left input workspace and larger right result workspace demonstrate the analysis mechanism. Before a run, the right side explains the sequence in a useful empty state. After a run, the probability, horizon, threshold and verdict lead into the contribution explanation. Smaller layouts stack without hiding the analytical task.

SIGNATURE INTERACTION: Original profile / What-if scenario. Preserve the original, edit supported financial fields, apply changes, compare original and scenario probabilities and percentage-point difference, inspect changed fields and refreshed explanations, and reset. State that scenario changes demonstrate model behavior, not real-world consequences. Input/model edits invalidate explanations and mark retained results outdated; stale requests cannot overwrite newer selections.

FORM: Four real routes — `/analyze`, `/performance`, `/lab`, `/methodology` — with a compact fixed desktop rail, off-canvas mobile navigation, paired evidence panels, readable tables and plain-language chart captions. No decorative hero or comp reproduction is required.

EVIDENCE CONTRACT: v1.1 defaults to XGBoost from stored development CV AP. v1.0 selected Random Forest on policy validation. Frozen comparators reproduced existing metrics exactly; final-test results predate migration and are not newly untouched. Global/pilot evidence remains explicitly labeled Random Forest / credit-default-v1.0. Current local explanations match their selected complete predictor.

STATES: startup loading/retry, validated field errors, processing, empty analysis, completed results, outdated retained results, optional LIME, scenario comparison/reset, saved-evidence loading/retry, chart fallback and explicit export/print. Functional transitions respect reduced motion.

FINISH: Source documentation extracted from the current React implementation. Verification supplied by the build thread: production build, 30 API/integrity tests and three browser workflows passed. Visual-review disposition remains the independent finish reviewer's responsibility; this document is not a substitute for that review. DESIGN.md and .impeccable/design.json must be refreshed together after material visual changes.
