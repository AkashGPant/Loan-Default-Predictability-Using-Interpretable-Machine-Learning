---
name: Credit Default XAI
description: A working paper you can operate. Numbered figures and tables, frozen-protocol stamps and one sans on white paper with a teal journal rail.
colors:
  paper: "#FFFFFF"
  ink: "#1A1D21"
  caption-ink: "#3B424A"
  muted: "#5B6470"
  rule: "#E3E6E8"
  field-border: "#D5DCDA"
  axis-line: "#C9D1CF"
  reference-line: "#A0A8B0"
  panel: "#F4F6F5"
  rail: "#123B3A"
  rail-raised: "#1E5552"
  rail-rule: "#2C5A58"
  rail-text: "#E6EFED"
  rail-accent: "#9FD3CC"
  teal: "#1E6F6A"
  teal-tint: "#E8F2F0"
  selection: "#CDE5E1"
  partition-dev: "#C9D8D5"
  partition-val: "#7FA7A2"
  default-class: "#C2410C"
  default-tint: "#F6DCCD"
  no-default: "#2B6CB0"
  no-default-tint: "#DCE6F2"
  awaiting: "#B7791F"
  awaiting-stamp-ink: "#8A4B12"
  awaiting-ink: "#5E3A0E"
  awaiting-wash: "#FFF8EC"
  model-logistic: "#6B7A99"
  model-tree: "#B7791F"
  model-xgboost: "#7B4FA0"
typography:
  display:
    fontFamily: "Source Sans 3, Source Sans Pro, sans-serif"
    fontSize: "clamp(2.8rem, 6vw, 4rem)"
    fontWeight: 700
    lineHeight: 1
    letterSpacing: "-0.02em"
    fontFeature: "tnum"
  headline:
    fontFamily: "Source Sans 3, Source Sans Pro, sans-serif"
    fontSize: "2.25rem"
    fontWeight: 700
    letterSpacing: "-0.01em"
    fontFeature: "tnum"
  title:
    fontFamily: "Source Sans 3, Source Sans Pro, sans-serif"
    fontSize: "1.5rem"
    fontWeight: 700
    letterSpacing: "-0.01em"
    fontFeature: "tnum"
  title-sm:
    fontFamily: "Source Sans 3, Source Sans Pro, sans-serif"
    fontSize: "1.2rem"
    fontWeight: 600
    letterSpacing: "-0.01em"
  lead:
    fontFamily: "Source Sans 3, Source Sans Pro, sans-serif"
    fontSize: "1.05rem"
    fontWeight: 400
  verdict:
    fontFamily: "Source Sans 3, Source Sans Pro, sans-serif"
    fontSize: "1.15rem"
    fontWeight: 700
  body:
    fontFamily: "Source Sans 3, Source Sans Pro, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    fontFeature: "tnum"
  table:
    fontFamily: "Source Sans 3, Source Sans Pro, sans-serif"
    fontSize: "0.93rem"
    fontWeight: 400
    fontFeature: "tnum"
  caption:
    fontFamily: "Source Sans 3, Source Sans Pro, sans-serif"
    fontSize: "0.92rem"
    fontWeight: 400
    lineHeight: 1.45
    fontFeature: "tnum"
  label-stamp:
    fontFamily: "Source Sans 3, Source Sans Pro, sans-serif"
    fontSize: "0.78rem"
    fontWeight: 700
    letterSpacing: "0.06em"
rounded:
  stamp: "4px"
  base: "6px"
  track: "7px"
  block: "8px"
  panel: "10px"
spacing:
  gutter-mobile: "1rem"
  page-top: "2.2rem"
  section-gap: "2.4rem"
  caption-after: "1.4rem"
  stamp-gap: "0.5rem"
  cell: "0.4rem 0.6rem"
components:
  button-primary:
    backgroundColor: "{colors.teal}"
    textColor: "{colors.paper}"
    rounded: "{rounded.base}"
  stamp:
    textColor: "{colors.teal}"
    typography: "{typography.label-stamp}"
    rounded: "{rounded.stamp}"
    padding: "0.18rem 0.55rem"
  stamp-warn:
    textColor: "{colors.awaiting-stamp-ink}"
    typography: "{typography.label-stamp}"
    rounded: "{rounded.stamp}"
    padding: "0.18rem 0.55rem"
  figure-caption:
    textColor: "{colors.caption-ink}"
    typography: "{typography.caption}"
  scope-block:
    backgroundColor: "{colors.panel}"
    textColor: "{colors.ink}"
    rounded: "{rounded.block}"
    padding: "0.85rem 1rem"
  awaiting-block:
    backgroundColor: "{colors.awaiting-wash}"
    textColor: "{colors.awaiting-ink}"
    rounded: "{rounded.block}"
    padding: "0.7rem 1rem"
  inputs-panel:
    backgroundColor: "{colors.panel}"
    rounded: "{rounded.panel}"
    padding: "0.85rem 0.75rem 0.5rem"
  inputs-panel-field:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.base}"
  probability-readout:
    textColor: "{colors.ink}"
    typography: "{typography.display}"
  probability-track:
    rounded: "{rounded.track}"
    height: "14px"
  table-paper:
    textColor: "{colors.ink}"
    typography: "{typography.table}"
    padding: "{spacing.cell}"
  table-cell-changed:
    backgroundColor: "{colors.teal-tint}"
    textColor: "{colors.teal}"
  mobile-result:
    backgroundColor: "{colors.paper}"
    rounded: "{rounded.block}"
    padding: "0.6rem 0.8rem"
  nav-rail:
    backgroundColor: "{colors.rail}"
    textColor: "{colors.rail-text}"
  nav-rail-active:
    backgroundColor: "{colors.rail-raised}"
    textColor: "{colors.rail-text}"
    rounded: "{rounded.base}"
---

# Design System: Credit Default XAI

## Overview

**Creative North Star: "The Working Paper"**

The dashboard reads as a research paper that happens to be operable. White paper ground, near-black ink, a deep journal-cover teal rail on the left, and pages numbered §1 to §4 like sections of a manuscript. Every chart and every table is a numbered Figure or Table followed by a caption that states what it shows, the sample, the units, the check, and the source artifact. Nothing on screen is allowed to look more confident than the file it came from.

Density is that of a well-set paper: generous section breaks, one column of prose capped near 72 to 90 characters, figures at full width or paired at equal width on shared axes. Colour carries meaning, not mood. Orange and blue belong to the two outcome classes, teal marks the frozen protocol and the current selection, amber marks what is not finished yet. The page is flat; ruled lines and a pale panel do the structural work.

The system refuses the default Streamlit metric-card dashboard with captionless charts. It is light by design, because it is shown equally on a projector to a panel and on an evaluator's laptop.

**Key Characteristics:**
- Numbered Figure/Table captions with sample, units, check and source under every exhibit.
- § section numbering in teal, from page title (§2) down to subsection (2.3) and tab label.
- Outlined uppercase protocol stamps beside page titles ("Frozen · Random Forest · threshold 28.2%").
- One family (Source Sans 3) with tabular figures everywhere.
- Fixed orders: fixed status cells, fixed what-if columns, fixed model line styles, fixed 0–1 axes.
- Flat paper surfaces, hairline rules, one pale panel for inputs and scope notes.

## Colors

A restrained paper palette where every hue is a semantic signal: two class colours, one protocol teal, one "unfinished" amber, and grey ink for everything else.

### Primary
- **Journal Teal** (teal): the protocol and selection colour. Section numbers, stamps, focus rings, links, the primary button, the selected model's line, the validity line under the form, pass markers, and changed cells in the what-if table. Never used to mean a class outcome.
- **Journal Cover** (rail): the navigation rail behind the § page list. With its raised step (rail-raised) for the active page, its rule (rail-rule) for separators, its pale text (rail-text) and its light accent (rail-accent) for sidebar widgets.
- **Teal Wash** (teal-tint) and **Selection Mist** (selection): the changed-cell background and the text selection highlight.
- **Partition Ramp** (partition-dev, partition-val, teal): the three-step teal ramp for model development, policy validation and final test in Figure 1.1. Darkest = used once, last.

### Secondary
- **Default Orange** (default-class): the positive class. SHAP contributions that raise the score, the "Flagged" verdict, the client dot above threshold, the PDP average line, failed checks, late repayment cells. Its tint (default-tint) fills the above-threshold side of the probability scale.
- **No-Default Blue** (no-default): the negative class. Contributions that lower the score, the "Not flagged" verdict, the dot below threshold. Its tint (no-default-tint) fills the below-threshold side. Orange and blue together are the colour-blind-safe class pair.

### Tertiary
- **Awaiting Amber** (awaiting): the "not yet" family. Dashed border of the Awaiting integration block and the border of warning stamps, with its deep text (awaiting-stamp-ink, awaiting-ink) and cream wash (awaiting-wash).
- **Model identities** (model-logistic slate, model-tree ochre, Random Forest = teal, model-xgboost violet): one colour per model, paired with one dash style.

### Neutral
- **Paper** (paper): page and every plot background, forced white so Streamlit cannot repaint plots with the panel colour.
- **Ink** (ink): body text, headings, table head rule (2px), threshold tick, error bars.
- **Caption Ink** (caption-ink): caption body text, one step softer than ink so captions read as apparatus.
- **Muted Slate** (muted): lead paragraphs, table header labels, source attributions, scale ticks, model totals in the waterfall.
- **Hairline** (rule): section-heading underlines, table row rules, plot gridlines.
- **Field Border** (field-border), **Axis Line** (axis-line), **Reference Line** (reference-line): input and block borders, plot axes and waterfall connectors, the dotted chance and perfect-calibration diagonals.
- **Panel** (panel): the inputs panel, scope note, dataframe header and the low end of the confusion-matrix fill.

### Named Rules
**The Two-Class Rule.** Orange means default, blue means no default, everywhere: bars, dots, verdicts, swarm colour ends, scale fills. Neither is ever decorative.

**The Teal Is Protocol Rule.** Teal marks what is frozen, selected, valid or changed. If a teal element does not answer "which one is the current/frozen/selected thing", it should be ink.

**The Amber Means Unfinished Rule.** Amber appears only on work that is not yet wired to a saved artifact or on a warning stamp. A finished result never wears amber.

## Typography

**Body Font:** Source Sans 3 (Streamlit's bundled sans; fallback Source Sans Pro, sans-serif)
**Display, Label and Chart Font:** the same family. Plotly's template and the printable HTML report use it too.

**Character:** One workhorse sans in a paper's hierarchy: weight and size do the ranking, tabular figures keep every number aligned, and section numbers in teal give the page its manuscript voice.

### Hierarchy
- **Display** (700, clamp(2.8rem, 6vw, 4rem), line-height 1, -0.02em): the client's probability on §2 only. The one full-contrast number on the page.
- **Headline** (700, 2.25rem, -0.01em; 1.7rem under 640px): page titles, prefixed by the teal § number.
- **Title** (700, 1.5rem, -0.01em): numbered subsections (1.4 Frozen protocol), with 2.4rem above and a 1px hairline beneath.
- **Title small** (600, 1.2rem): h3 level; Streamlit default spacing.
- **Verdict** (700, 1.15rem): "Flagged / Not flagged" line in the class colour, with a 0.92rem muted outcome line beneath.
- **Lead** (400, 1.05rem, muted, max 72ch): one-sentence page purpose under the title.
- **Body** (400, 1rem / 16px base): prose and lists.
- **Table** (400, 0.93rem): paper tables; header 600 in muted.
- **Caption** (400, 0.92rem, line-height 1.45, max 90ch): figure and table captions; the label ("Figure 2.1") in bold ink.
- **Label stamp** (700, 0.78rem, 0.06em, uppercase): protocol stamps and the run-in "Awaiting integration" label.

### Named Rules
**The One Family Rule.** Source Sans 3 only. Hierarchy comes from weight (400/600/700) and size, never from a second face or a monospace display.

**The Tabular Figures Rule.** `font-variant-numeric: tabular-nums` is set on the whole app. Numbers in tables right-align; minus signs are typographic (−), not hyphens.

## Layout

Wide layout with the content column capped at 1320px and 2.2rem above the title. The teal rail on the left groups pages under Study, Model and Evidence. Page anatomy is fixed: title row (title left, stamps right, wrapping together), lead, then numbered sections or numbered tabs (2.2 LIME check, 4.1 Global SHAP).

§2 splits 5:7 with a large gap: inputs panel left, result and Figure 2.1 right. Evidence pages pair comparable figures in two equal columns; curve figures share fixed 0–1 axes and a 420px height. Captions sit directly under their exhibit with 1.4rem after. Prose blocks are capped at 72ch (lead) and 90ch (captions, scope, awaiting). The repayment grid is two cells per row in calendar order Sep → Apr; late months are marked in place with a 2px orange border instead of moving.

**Responsive (under 640px):** Streamlit columns stack; side gutters drop to 1rem; the page title drops to 1.7rem; a bordered mobile result line (probability, verdict, threshold) appears above the inputs so a phone sees the answer first; partition labels in Figure 1.1 stack vertically; caption sources may wrap. Wide tables scroll horizontally inside their own wrapper.

**The Fixed Columns Rule.** Status cells, what-if columns and model order never reorder or hide when values change. Changes are marked in place (teal cell, orange border), so before/after reading needs no hunting.

## Elevation & Depth

The system is flat. Depth comes from tonal layering (white paper, pale panel, deep rail) and from rules: 1px hairlines under section titles and table rows, a 2px ink rule under table heads. The only shadow is on the client dot of the probability scale (`box-shadow: 0 1px 3px rgba(0,0,0,.25)`), which lifts the dot off its track with a 3px white ring.

**The Paper Is Flat Rule.** No card shadows, no lifted panels, no hover elevation. If something needs separating, use the panel tone or a rule.

## Shapes

Gently softened rectangles. Stamps take the tightest corner (4px); inputs, buttons and the partition bar the base (6px); scope, awaiting and mobile-result blocks 8px; the inputs panel the softest (10px). The probability track is a 14px pill (7px). Round forms are reserved for data: the client dot and the pass/fail markers (0.8rem circles, filled = passed, hollow = not run, orange = failed). Borders are 1px solid for blocks, 2px solid for stamps, and 1px dashed amber only for Awaiting integration; the threshold tick is a 2px dashed ink line.

## Components

### Buttons
- **Shape:** base corner (6px), Streamlit native.
- **Primary:** teal fill, white text; reserved for the one on-demand action on a view (Run LIME explanation).
- **Secondary / downloads:** Streamlit's bordered default, full column width, labelled with the file they produce ("Download final_test_results.csv").
- **Focus:** 2px solid teal outline at 2px offset, app-wide.

### Stamps (signature)
Outlined uppercase labels that certify protocol state: teal text and 2px teal border at 4px corners; the warning variant uses deep amber text with an amber border ("Not for lending decisions", "Reliability: prototype pilot"). They sit to the right of the page title and wrap below it on narrow screens; one also sits inline beside the 30,000-clients figure ("Test evaluated once"). They are permanent statements, never buttons.

### Figure and Table Captions (signature)
Every chart and table is followed by a caption paragraph: bold "Figure n.m" or "Table n.m" in ink, then the claim with sample, units and the check (reconstruction error, CI, fidelity rule), then "Source: path/to/artifact" in muted, kept on one line on desktop. Numbering follows the section (Figure 2.1 lives in §2).

### Awaiting Integration Block
A dashed amber 1px block on a cream wash, 8px corners, max 90ch, with a run-in bold uppercase "Awaiting integration" label followed by what is missing and, on the next line, how to produce it. Used wherever a planned result has no saved artifact yet.

### Scope Note
Panel-toned block with a 1px field-border outline and 8px corners, ink text, max 90ch. States the study scope and positive-class definition at the top of §1.

### Inputs Panel
Panel-toned container (10px corners) holding the example selector and the form; fields inside switch to white so they read as paper slips on the panel. Ends with a teal validity line led by a filled teal marker ("22 of 22 fields valid · within training ranges").

### Probability Readout and Scale
Display-size probability, a muted one-line definition, then a 14px track split at the threshold (blue tint below, orange tint above), a 2px dashed ink threshold tick, the client's 24px dot in the class colour with a white ring, and 0% / threshold / 100% ticks. The verdict follows in the class colour. This block is the only full-contrast result on the page.

### Paper Tables
Semantic HTML tables: left-aligned muted 600 headers over a 2px ink rule, 1px hairline row rules, 0.4rem by 0.6rem cells, numeric columns right-aligned. Changed cells (what-if) take a teal wash with bold teal text in the same fixed column. Streamlit dataframes are used for long metric grids, with a panel header and three-decimal number formatting.

### Charts
Plotly "paper" template: white background, hairline grid, axis-line ticks outside, horizontal legend top-left at 13px, 14px ink text. Each model keeps one colour and one dash everywhere (Logistic Regression slate dotted, shallow Decision Tree ochre dashed, Random Forest teal solid, XGBoost violet dash-dot); the selected model is the only heavy line (3.5px vs 2px) and is suffixed "(selected)". Reference diagonals are dotted reference-line grey and named in the caption, not the legend. The mode bar is hidden.

### Navigation
Teal rail with grouped § page links at 1rem (Study / Model / Evidence), the active page on the raised rail tone. A study identity block below: bold product name, "Working paper · model version", then a small muted scope line. No sidebar border.

## Do's and Don'ts

### Do:
- **Do** give every chart and table a numbered "Figure n.m" / "Table n.m" caption with sample, units, the check performed and "Source:" artifact path.
- **Do** number pages §1–§4 and subsections n.m, with the number in teal (#1E6F6A) ahead of the title.
- **Do** use orange (#C2410C) for default / raises-score and blue (#2B6CB0) for no-default / lowers-score, and nothing else.
- **Do** keep each model's colour and dash fixed across every figure; only the selected model is solid at 3.5px.
- **Do** share fixed 0–1 axes across comparable figures and keep column orders fixed; mark changes in place.
- **Do** label anything not backed by a saved artifact with the Awaiting integration block.
- **Do** set figures, tables and numbers in Source Sans 3 with tabular figures and typographic minus signs.
- **Do** force white plot and paper backgrounds on every Plotly figure.

### Don't:
- **Don't** build metric-card rows or captionless charts; the numbered caption is the unit of evidence.
- **Don't** add a dark theme; the paper stays light for projectors and laptops.
- **Don't** use teal, amber or the model colours to encode a class outcome, or orange and blue as decoration.
- **Don't** reuse model colours for partitions; partitions use the teal ramp (#C9D8D5, #7FA7A2, #1E6F6A) with ink labels below the bar, never on the fills.
- **Don't** add shadows to cards, panels or buttons; the client dot is the only lifted object.
- **Don't** introduce a second typeface, a monospace display face, or eyebrow labels above titles; stamps sit beside the title, not over it.
- **Don't** reorder or hide what-if or status columns when values change.
