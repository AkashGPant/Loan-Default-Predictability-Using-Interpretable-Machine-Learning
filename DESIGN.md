---
name: CreditLens
description: A calm analytical workspace for interpretable credit-risk research.
colors:
  background: "#F7F8F6"
  surface: "#FFFFFF"
  rail: "#EEF2EF"
  ink: "#172824"
  muted: "#52635D"
  border: "#DCE4DF"
  field-border: "#b9c8c0"
  accent: "#126B58"
  accent-hover: "#0d5748"
  raises: "#B85A24"
  lowers: "#2866A6"
  control-hover: "#edf3ef"
  nav-hover: "#e2eae4"
  nav-active: "#dce9e1"
  nav-active-ink: "#095b48"
  row-selected: "#e9f2ed"
  badge-background: "#f1f6f2"
  badge-ink: "#32644e"
  badge-border: "#b8cfc1"
  notice-background: "#f8f2e7"
  notice-ink: "#725127"
  notice-border: "#dfcfb6"
  error-background: "#fff0ec"
  error-ink: "#9d351e"
  error-border: "#e9bead"
  track: "#e1e9e4"
  chart-grid: "#e9eeeb"
typography:
  display:
    fontFamily: "Source Sans 3, sans-serif"
    fontSize: "4.6rem"
    fontWeight: 600
    lineHeight: 1.1
    letterSpacing: "-0.04em"
  headline:
    fontFamily: "Source Sans 3, sans-serif"
    fontSize: "clamp(1.8rem, 2.6vw, 2.5rem)"
    fontWeight: 600
    lineHeight: 1.13
    letterSpacing: "-0.025em"
  title:
    fontFamily: "Source Sans 3, sans-serif"
    fontSize: "1.4rem"
    fontWeight: 600
    lineHeight: 1.25
    letterSpacing: "-0.015em"
  body:
    fontFamily: "Source Sans 3, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Source Sans 3, sans-serif"
    fontSize: "0.88rem"
    fontWeight: 600
    lineHeight: 1.25
  caption:
    fontFamily: "Source Sans 3, sans-serif"
    fontSize: "0.84rem"
    lineHeight: 1.4
  table:
    fontFamily: "Source Sans 3, sans-serif"
    fontSize: "0.94rem"
  chart:
    fontFamily: "Source Sans 3, sans-serif"
    fontSize: "14px"
rounded:
  badge: "4px"
  input: "5px"
  control: "6px"
  panel: "8px"
spacing:
  control-gap: "8px"
  field-gap: "6px"
  section-gap: "30px"
  analysis-gap: "28px"
  gutter-desktop: "38px"
  gutter-mobile: "16px"
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.surface}"
    rounded: "{rounded.control}"
    padding: "9px 14px"
  button-primary-hover:
    backgroundColor: "{colors.accent-hover}"
    textColor: "{colors.surface}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.control}"
    padding: "9px 14px"
  input:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    rounded: "{rounded.input}"
    padding: "8px 10px"
  result:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.panel}"
    padding: "27px"
  badge:
    backgroundColor: "{colors.badge-background}"
    textColor: "{colors.badge-ink}"
    rounded: "{rounded.badge}"
    padding: "4px 9px"
  notice:
    backgroundColor: "{colors.notice-background}"
    textColor: "{colors.notice-ink}"
    rounded: "{rounded.control}"
    padding: "12px 15px"
  navigation-active:
    backgroundColor: "{colors.nav-active}"
    textColor: "{colors.nav-active-ink}"
    rounded: "{rounded.control}"
    padding: "12px 10px"
---

# Design System: CreditLens

## Overview

**Creative North Star: "The Analytical Workspace"** — descriptive shorthand for the user's pinned calm, precise direction, extracted from the shipping React implementation rather than a new identity proposal.

Warm neutral ground, white work surfaces, dark green-charcoal text and a pale sidebar keep the analytical content central. Restrained teal identifies actions and selection. A single locally bundled sans-serif and tabular numerals make inputs, estimates and evidence feel part of one instrument.

Key characteristics are readable evidence, modest rounded borders, compact controls, and a strong probability readout. This document supersedes the Streamlit visual contract; preserved documents in `docs/legacy-*.md` are historical references. Sources: `frontend/src/style.css`, `main.tsx`, `App.tsx`, `Evidence.tsx` and `shared.tsx`.

## Colors

### Primary

Deep teal (`accent`) marks primary actions, active analysis, probability markers and principal chart traces. Its darker hover state stays quiet. Pale green navigation and selected rows distinguish the current context.

### Secondary

Burnt orange (`raises`) and blue (`lowers`) communicate contribution direction. Signs, labels and captions carry the same information. Blue is also the keyboard-focus color; orange can mark flagged results and invalid fields. These colors are not an exclusive global outcome-class encoding.

### Neutral

Warm background, white surface and pale rail establish depth. Ink carries headings and estimates; muted text carries explanatory prose and captions. Border and field-border separate work areas without heavy boxes. Notices use a cream wash; errors use a pale warm-red wash with explicit text.

**The Direction Rule.** A contribution's color must agree with its sign and its stated raises/lowers meaning. Probability totals and reference points use teal, not a fabricated contribution direction.

## Typography

Source Sans 3 is bundled locally through `@fontsource/source-sans-3` at weights 400, 600 and 700. The fallback is sans-serif. Root tabular numerals support probability and table comparison. Plotly uses the same family.

The display role is the probability readout, while headline is the page heading and title is the section heading. Prose uses 1.5 line height and a maximum measure of 78ch. Page headings balance lines and cap at 27ch. Labels remain persistent above fields. Below the mobile breakpoint, the heading is 1.9rem and probability is 4rem; input/select text is 16px. Chart captions use 1.45 line height, a slight variation from generic captions.

## Layout

A fixed 238px sidebar and 66px top bar frame a workspace capped at 1680px. Desktop main padding is 36px 38px 60px. Selection controls sit above the analysis area. Analyze Client uses `minmax(320px,.85fr) minmax(0,1.35fr)` columns with a 28px gap; at 1600px and above, the input column is 440px. Forms retain two internal columns. Evidence panels pair in equal columns and wide tables scroll within their wrapper.

At 1190px and below, the rail narrows to 210px, gutters to 24px, and analytical gaps tighten. At 950px and below, analysis and evidence columns stack. At 700px and below, navigation becomes a 245px off-canvas panel with a toggle, main gutters become 16px, selection controls stack, and tables retain a 560px minimum width inside a scroll container. Print hides the app shell and exposes the report with 18mm page margins.

## Elevation & Depth

White panels and fine borders provide the normal depth. Cards and buttons have no lifted shadows. The mobile navigation has one structural shadow (`8px 0 30px #17282420`) to distinguish the overlay. Active form tabs use an inset 2px teal underline. The probability marker uses a border and outline rather than a shadow.

## Shapes

Panels and empty states have modest rounded corners; inputs are slightly tighter, badges tighter again. Controls use the middle radius. The brand mark has a 9px corner and probability markers are circular. Most boundaries are 1px; table headers use a stronger 2px rule. Empty states use a dashed boundary to distinguish readiness from results.

## Components

### Buttons and fields

Buttons are compact, semibold and at least 42px high; the main action fills available form-action width. Secondary actions are white with fine borders and a pale hover fill. Inputs use visible borders and persistent labels. Disabled controls use a pale neutral fill; processing buttons lower opacity and show a wait cursor. Invalid controls get an orange border and outline alongside field error text.

Focus is a 3px blue outline offset by 3px. Buttons transition background for 100ms ease-out and the mobile rail transitions its transform for 180ms ease-out only when reduced motion is not requested.

### Navigation and status

The sidebar uses icon-and-text links, a pale active fill and semibold current-page label with `aria-current`. Research badges are small sentence-case labels, not uppercase protocol stamps. The top bar identifies the current route and release readiness. The skip link becomes visible on focus.

### Results and explanations

The probability readout sits above a neutral track, teal score dot and dashed experimental-threshold tick. A textual verdict carries the classification. The result preserves a visible outdated state after inputs change. An initial dashed empty state explains the analysis sequence; loading and failure states provide status and retry behavior.

SHAP presents three leading factors and a horizontal waterfall, with signed percentage-point contributions and a nearby reference, reconstruction check, configuration and runtime. LIME uses model/surrogate/fidelity tables plus a limitation notice. Neither explanation claims causality.

### Evidence and charts

Comparison tables use thin row rules, readable captions and a pale selected row. Plotly charts have white plot and paper backgrounds, readable labels, responsive resizing and plain-language captions. ROC, precision–recall and calibration plots use fixed 0–1 axes and dotted reference lines. Global-study notices state the saved model/version independently of the local selector. Details disclosures hold longer methodology text.

## Do's and Don'ts

- Do retain the pinned warm palette, locally bundled font, tabular figures and labeled contribution directions.
- Do keep model/version, partition, units and caveats attached to their evidence.
- Do retain semantic tables, keyboard focus, captions, responsive overflow and reduced-motion behavior.
- Don't apply legacy Streamlit section numbering, dark journal rail, uppercase stamps or mandatory numbered-figure styling to new React screens.
- Don't replace the analytical content with decorative imagery or invented benchmark claims.
- Don't imply that a selected local predictor changes the saved v1.0 Random Forest global study.
