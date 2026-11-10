# Legacy Streamlit design sidecar

```json
{
  "schemaVersion": 2,
  "generatedAt": "2026-10-30T00:00:00Z",
  "title": "Design System: Credit Default XAI",
  "extensions": {
    "colorMeta": {
      "ink": {
        "role": "neutral",
        "displayName": "Ink",
        "canonical": "oklch(22.9% 0.009 255.6)",
        "tonalRamp": [
          "#090B0F",
          "#222529",
          "#3F4247",
          "#5E6266",
          "#7F8388",
          "#A1A5AB",
          "#C5C9CF",
          "#EBEFF5"
        ]
      },
      "muted": {
        "role": "neutral",
        "displayName": "Muted Slate",
        "canonical": "oklch(50.0% 0.022 255.6)",
        "tonalRamp": [
          "#080B11",
          "#21252C",
          "#3A434E",
          "#59626E",
          "#7A8390",
          "#9CA6B3",
          "#C0CAD8",
          "#E9EFF8"
        ]
      },
      "rule": {
        "role": "neutral",
        "displayName": "Hairline",
        "canonical": "oklch(92.3% 0.004 236.5)",
        "tonalRamp": [
          "#0A0B0D",
          "#232527",
          "#404244",
          "#5F6263",
          "#808384",
          "#A3A5A7",
          "#C7C9CB",
          "#ECEFF1"
        ]
      },
      "rail": {
        "role": "primary",
        "displayName": "Journal Cover",
        "canonical": "oklch(32.4% 0.045 192.9)",
        "tonalRamp": [
          "#000F0E",
          "#142929",
          "#224A48",
          "#426A68",
          "#628B8A",
          "#85AEAD",
          "#A8D3D1",
          "#DBF5F3"
        ]
      },
      "teal": {
        "role": "primary",
        "displayName": "Journal Teal",
        "canonical": "oklch(49.3% 0.076 189.0)",
        "tonalRamp": [
          "#00110F",
          "#002C29",
          "#004E4A",
          "#1E6F6A",
          "#45918B",
          "#69B5AF",
          "#8EDAD3",
          "#CDF9F5"
        ],
        "projectRamp": [
          "#C9D8D5",
          "#7FA7A2",
          "#1E6F6A"
        ],
        "note": "projectRamp is the partition ramp used in Figure 1.1 (partition-dev, partition-val, teal)."
      },
      "panel": {
        "role": "neutral",
        "displayName": "Panel",
        "canonical": "oklch(97.1% 0.002 165.1)",
        "tonalRamp": [
          "#0A0B0B",
          "#242525",
          "#414242",
          "#606261",
          "#818382",
          "#A4A5A4",
          "#C8CAC9",
          "#EDEFEE"
        ]
      },
      "default-class": {
        "role": "secondary",
        "displayName": "Default Orange",
        "canonical": "oklch(55.3% 0.174 38.4)",
        "tonalRamp": [
          "#290000",
          "#4B0600",
          "#771E00",
          "#9C4122",
          "#C36345",
          "#EA8667",
          "#FFAA8A",
          "#FFD7BB"
        ]
      },
      "no-default": {
        "role": "secondary",
        "displayName": "No-Default Blue",
        "canonical": "oklch(52.4% 0.126 252.3)",
        "tonalRamp": [
          "#000929",
          "#032548",
          "#004182",
          "#2163A6",
          "#4585CB",
          "#68A9F2",
          "#8BCEFF",
          "#CBF3FF"
        ]
      },
      "awaiting": {
        "role": "tertiary",
        "displayName": "Awaiting Amber",
        "canonical": "oklch(62.6% 0.125 70.4)",
        "tonalRamp": [
          "#1D0200",
          "#3B1C00",
          "#693100",
          "#8D5100",
          "#B17315",
          "#D69643",
          "#FDBB69",
          "#FFE7B8"
        ]
      }
    },
    "typographyMeta": {
      "display": {
        "displayName": "Display",
        "purpose": "The client's probability on §2 only."
      },
      "headline": {
        "displayName": "Headline",
        "purpose": "Page titles with teal § number; 1.7rem under 640px."
      },
      "title": {
        "displayName": "Title",
        "purpose": "Numbered subsections, hairline beneath, 2.4rem above."
      },
      "title-sm": {
        "displayName": "Title small",
        "purpose": "h3 level."
      },
      "lead": {
        "displayName": "Lead",
        "purpose": "One-sentence page purpose in muted, max 72ch."
      },
      "verdict": {
        "displayName": "Verdict",
        "purpose": "Flagged / Not flagged line in the class colour."
      },
      "body": {
        "displayName": "Body",
        "purpose": "Prose and lists, 16px base."
      },
      "table": {
        "displayName": "Table",
        "purpose": "Paper tables; header 600 muted."
      },
      "caption": {
        "displayName": "Caption",
        "purpose": "Numbered Figure/Table captions, max 90ch."
      },
      "label-stamp": {
        "displayName": "Label stamp",
        "purpose": "Uppercase protocol stamps and the Awaiting integration run-in label."
      }
    },
    "shadows": [
      {
        "name": "client-dot",
        "value": "0 1px 3px rgba(0,0,0,.25)",
        "purpose": "Only shadow in the system: lifts the client dot off the probability track."
      }
    ],
    "motion": [],
    "breakpoints": [
      {
        "name": "mobile",
        "value": "640px",
        "purpose": "Below: columns stack, 1rem gutters, h1 1.7rem, mobile result line shown, partition labels stack, caption sources wrap."
      }
    ],
    "focus": {
      "value": "outline: 2px solid #1E6F6A; outline-offset: 2px",
      "purpose": "App-wide :focus-visible ring."
    },
    "layout": {
      "maxWidth": "1320px",
      "analyzeColumns": "5:7",
      "leadMeasure": "72ch",
      "captionMeasure": "90ch"
    },
    "charts": {
      "plotlyTemplate": "paper",
      "modelStyles": {
        "Logistic Regression": [
          "#6B7A99",
          "dot"
        ],
        "Decision Tree (shallow)": [
          "#B7791F",
          "dash"
        ],
        "Random Forest": [
          "#1E6F6A",
          "solid"
        ],
        "XGBoost": [
          "#7B4FA0",
          "dashdot"
        ]
      },
      "lineWidth": {
        "selected": 3.5,
        "other": 2
      },
      "referenceLine": "#A0A8B0, dot, 1.5px",
      "swarmScale": [
        "#2B6CB0",
        "#D9D2C9",
        "#C2410C"
      ],
      "gridColor": "#E3E6E8",
      "axisColor": "#C9D1CF"
    }
  },
  "components": [
    {
      "name": "Primary Button",
      "kind": "button",
      "refersTo": "button-primary",
      "description": "The single on-demand action on a view (Run LIME explanation).",
      "html": "<button class=\"ds-btn-primary\">Run LIME explanation</button>",
      "css": ":host{--ink:#1A1D21;--muted:#5B6470;--teal:#1E6F6A;--rail:#123B3A;--panel:#F4F6F5;--default:#C2410C;--nodefault:#2B6CB0;--rule:#E3E6E8;font-family:'Source Sans 3','Source Sans Pro',sans-serif;font-variant-numeric:tabular-nums;color:#1A1D21}.ds-btn-primary{background:var(--teal,#1E6F6A);color:#FFFFFF;border:1px solid var(--teal,#1E6F6A);border-radius:6px;padding:.4rem .9rem;font:600 1rem 'Source Sans 3','Source Sans Pro',sans-serif;cursor:pointer;transition:background .15s}.ds-btn-primary:focus-visible{outline:2px solid var(--teal,#1E6F6A);outline-offset:2px}"
    },
    {
      "name": "Protocol Stamp",
      "kind": "chip",
      "refersTo": "stamp",
      "description": "Outlined uppercase protocol label beside a page title; the warn variant marks scope limits and pilots.",
      "html": "<span class=\"ds-stamp\">Frozen · Random Forest · threshold 28.2%</span> <span class=\"ds-stamp ds-stamp-warn\">Not for lending decisions</span>",
      "css": ":host{--ink:#1A1D21;--muted:#5B6470;--teal:#1E6F6A;--rail:#123B3A;--panel:#F4F6F5;--default:#C2410C;--nodefault:#2B6CB0;--rule:#E3E6E8;font-family:'Source Sans 3','Source Sans Pro',sans-serif;font-variant-numeric:tabular-nums;color:#1A1D21}.ds-stamp{display:inline-block;font:700 .78rem 'Source Sans 3','Source Sans Pro',sans-serif;letter-spacing:.06em;text-transform:uppercase;color:var(--teal,#1E6F6A);border:2px solid var(--teal,#1E6F6A);border-radius:4px;padding:.18rem .55rem}.ds-stamp-warn{color:#8A4B12;border-color:#B7791F}"
    },
    {
      "name": "Figure Caption",
      "kind": "custom",
      "refersTo": "figure-caption",
      "description": "Signature move: numbered label, claim with sample, units and check, then the source artifact.",
      "html": "<p class=\"ds-cap\"><b>Figure 3.1</b> ROC curves, final test; dotted diagonal = chance. Fixed 0–1 axes shared by every curve figure. <span class=\"ds-src\">Source: results/evaluation_summary.json</span></p>",
      "css": ":host{--ink:#1A1D21;--muted:#5B6470;--teal:#1E6F6A;--rail:#123B3A;--panel:#F4F6F5;--default:#C2410C;--nodefault:#2B6CB0;--rule:#E3E6E8;font-family:'Source Sans 3','Source Sans Pro',sans-serif;font-variant-numeric:tabular-nums;color:#1A1D21}.ds-cap{color:#3B424A;font:400 .92rem/1.45 'Source Sans 3','Source Sans Pro',sans-serif;max-width:90ch;margin:.25rem 0 1.4rem}.ds-cap b{color:var(--ink,#1A1D21)}.ds-src{color:var(--muted,#5B6470);white-space:nowrap}"
    },
    {
      "name": "Awaiting Integration",
      "kind": "card",
      "refersTo": "awaiting-block",
      "description": "Marks planned work with no saved artifact yet, and how to produce it.",
      "html": "<div class=\"ds-awaiting\"><b>Awaiting integration</b>Bootstrap intervals for subgroup differences.<br><span>Not yet computed; read these rates as descriptive only.</span></div>",
      "css": ":host{--ink:#1A1D21;--muted:#5B6470;--teal:#1E6F6A;--rail:#123B3A;--panel:#F4F6F5;--default:#C2410C;--nodefault:#2B6CB0;--rule:#E3E6E8;font-family:'Source Sans 3','Source Sans Pro',sans-serif;font-variant-numeric:tabular-nums;color:#1A1D21}.ds-awaiting{border:1px dashed #B7791F;border-radius:8px;padding:.7rem 1rem;color:#5E3A0E;background:#FFF8EC;font-size:.93rem;max-width:90ch}.ds-awaiting b{letter-spacing:.04em;text-transform:uppercase;font-size:.78rem;margin-right:.4rem}"
    },
    {
      "name": "Scope Note",
      "kind": "card",
      "refersTo": "scope-block",
      "description": "Panel-toned statement of study scope at the top of §1.",
      "html": "<div class=\"ds-scope\">Historical credit-card default study (UCI dataset 350, Taiwan 2005). Not for lending decisions.</div>",
      "css": ":host{--ink:#1A1D21;--muted:#5B6470;--teal:#1E6F6A;--rail:#123B3A;--panel:#F4F6F5;--default:#C2410C;--nodefault:#2B6CB0;--rule:#E3E6E8;font-family:'Source Sans 3','Source Sans Pro',sans-serif;font-variant-numeric:tabular-nums;color:#1A1D21}.ds-scope{border:1px solid #D5DCDA;background:var(--panel,#F4F6F5);border-radius:8px;padding:.85rem 1rem;color:var(--ink,#1A1D21);max-width:90ch}"
    },
    {
      "name": "Probability Readout and Scale",
      "kind": "custom",
      "refersTo": "probability-readout",
      "description": "The one full-contrast result: display probability, 0–100 track split at the threshold, client dot, verdict.",
      "html": "<div class=\"ds-result\"><div class=\"ds-prob\">62.8%</div><div class=\"ds-prob-label\">Estimated probability of default next month (October 2005)</div><div class=\"ds-track\" style=\"background:linear-gradient(90deg,#DCE6F2 0 28.2%,#F6DCCD 28.2% 100%)\" role=\"img\" aria-label=\"Probability 62.8% against threshold 28.2%\"><span class=\"ds-thr\" style=\"left:28.2%\"></span><span class=\"ds-dot\" style=\"left:62.8%\"></span></div><div class=\"ds-ticks\"><span>0%</span><span>threshold 28.2%</span><span>100%</span></div><p class=\"ds-verdict\">Flagged: higher experimental risk<span>Recorded outcome: default · classified correctly</span></p></div>",
      "css": ":host{--ink:#1A1D21;--muted:#5B6470;--teal:#1E6F6A;--rail:#123B3A;--panel:#F4F6F5;--default:#C2410C;--nodefault:#2B6CB0;--rule:#E3E6E8;font-family:'Source Sans 3','Source Sans Pro',sans-serif;font-variant-numeric:tabular-nums;color:#1A1D21}.ds-result{padding:0 0 .7rem;border-bottom:1px solid #E3E6E8}.ds-prob{font-size:clamp(2.8rem,6vw,4rem);font-weight:700;line-height:1;letter-spacing:-.02em}.ds-prob-label{color:#5B6470;font-size:.95rem;margin-top:.35rem}.ds-track{position:relative;height:14px;border-radius:7px;margin:1.3rem 0 .5rem}.ds-thr{position:absolute;top:-9px;bottom:-9px;border-left:2px dashed #1A1D21}.ds-dot{position:absolute;top:-5px;width:24px;height:24px;margin-left:-12px;border-radius:50%;border:3px solid #fff;background:#C2410C;box-shadow:0 1px 3px rgba(0,0,0,.25)}.ds-ticks{display:flex;justify-content:space-between;color:#5B6470;font-size:.82rem}.ds-verdict{font-size:1.15rem;font-weight:700;margin-top:.9rem;color:#C2410C}.ds-verdict span{display:block;font-weight:400;font-size:.92rem;color:#5B6470;margin-top:.15rem}"
    },
    {
      "name": "Paper Table with Changed Cell",
      "kind": "custom",
      "refersTo": "table-paper",
      "description": "Fixed-column semantic table; what-if changes marked in place with a teal cell.",
      "html": "<table class=\"ds-table\"><thead><tr><th>Field</th><th>Meaning</th><th class=\"num\">Recorded</th><th class=\"num\">Your profile</th></tr></thead><tbody><tr><td><b>LIMIT_BAL</b></td><td>Credit limit</td><td class=\"num\">40,000</td><td class=\"num\">40,000</td></tr><tr><td><b>AGE</b></td><td>Age</td><td class=\"num\">55</td><td class=\"num changed\">35</td></tr></tbody></table>",
      "css": ":host{--ink:#1A1D21;--muted:#5B6470;--teal:#1E6F6A;--rail:#123B3A;--panel:#F4F6F5;--default:#C2410C;--nodefault:#2B6CB0;--rule:#E3E6E8;font-family:'Source Sans 3','Source Sans Pro',sans-serif;font-variant-numeric:tabular-nums;color:#1A1D21}.ds-table{border-collapse:collapse;width:100%;font:400 .93rem 'Source Sans 3','Source Sans Pro',sans-serif;font-variant-numeric:tabular-nums}.ds-table th{text-align:left;font-weight:600;color:#5B6470;border-bottom:2px solid #1A1D21;padding:.4rem .6rem}.ds-table td{border-bottom:1px solid #E3E6E8;padding:.4rem .6rem}.ds-table .num{text-align:right}.ds-table td.changed{color:#1E6F6A;font-weight:700;background:#E8F2F0}"
    },
    {
      "name": "Navigation Rail",
      "kind": "nav",
      "refersTo": "nav-rail",
      "description": "Teal journal rail with grouped § pages and the study identity block.",
      "html": "<nav class=\"ds-rail\"><div class=\"ds-grp\">Study</div><a href=\"#\">§1 Dataset &amp; Methodology</a><div class=\"ds-grp\">Model</div><a href=\"#\" class=\"active\" aria-current=\"page\">§2 Analyze Client</a><div class=\"ds-grp\">Evidence</div><a href=\"#\">§3 Model Performance</a><a href=\"#\">§4 Explainability Lab</a><div class=\"ds-id\"><b>Credit Default XAI</b><br>Working paper · credit-default-v1.0<small>Random Forest · threshold 28.2%. Not for lending decisions.</small></div></nav>",
      "css": ":host{--ink:#1A1D21;--muted:#5B6470;--teal:#1E6F6A;--rail:#123B3A;--panel:#F4F6F5;--default:#C2410C;--nodefault:#2B6CB0;--rule:#E3E6E8;font-family:'Source Sans 3','Source Sans Pro',sans-serif;font-variant-numeric:tabular-nums;color:#1A1D21}.ds-rail{background:#123B3A;color:#E6EFED;padding:1rem .75rem;width:220px;font:400 1rem 'Source Sans 3','Source Sans Pro',sans-serif}.ds-grp{font-size:.88rem;opacity:.85;margin:.9rem .5rem .3rem}.ds-rail a{display:block;color:#E6EFED;text-decoration:none;padding:.3rem .5rem;border-radius:6px}.ds-rail a:hover,.ds-rail a.active{background:#1E5552}.ds-rail a:focus-visible{outline:2px solid #9FD3CC;outline-offset:2px}.ds-id{margin-top:1.2rem;padding:0 .5rem;font-size:.95rem}.ds-id small{display:block;opacity:.75;margin-top:.5rem;font-size:.8rem}"
    }
  ],
  "narrative": {
    "northStar": "The Working Paper",
    "overview": "The dashboard reads as a research paper that happens to be operable. White paper ground, near-black ink, a deep journal-cover teal rail on the left, and pages numbered §1 to §4 like sections of a manuscript. Every chart and every table is a numbered Figure or Table followed by a caption that states what it shows, the sample, the units, the check, and the source artifact. Nothing on screen is allowed to look more confident than the file it came from.\n\nDensity is that of a well-set paper: generous section breaks, one column of prose capped near 72 to 90 characters, figures at full width or paired at equal width on shared axes. Colour carries meaning, not mood. Orange and blue belong to the two outcome classes, teal marks the frozen protocol and the current selection, amber marks what is not finished yet. The page is flat; ruled lines and a pale panel do the structural work.\n\nThe system refuses the default Streamlit metric-card dashboard with captionless charts. It is light by design, because it is shown equally on a projector to a panel and on an evaluator's laptop.",
    "keyCharacteristics": [
      "Numbered Figure/Table captions with sample, units, check and source under every exhibit.",
      "§ section numbering in teal, from page title (§2) down to subsection (2.3) and tab label.",
      "Outlined uppercase protocol stamps beside page titles (\"Frozen · Random Forest · threshold 28.2%\").",
      "One family (Source Sans 3) with tabular figures everywhere.",
      "Fixed orders: fixed status cells, fixed what-if columns, fixed model line styles, fixed 0–1 axes.",
      "Flat paper surfaces, hairline rules, one pale panel for inputs and scope notes."
    ],
    "rules": [
      {
        "name": "The Two-Class Rule",
        "body": "Orange means default, blue means no default, everywhere: bars, dots, verdicts, swarm colour ends, scale fills. Neither is ever decorative.",
        "section": "colors"
      },
      {
        "name": "The Teal Is Protocol Rule",
        "body": "Teal marks what is frozen, selected, valid or changed. If a teal element does not answer \"which one is the current/frozen/selected thing\", it should be ink.",
        "section": "colors"
      },
      {
        "name": "The Amber Means Unfinished Rule",
        "body": "Amber appears only on work that is not yet wired to a saved artifact or on a warning stamp. A finished result never wears amber.",
        "section": "colors"
      },
      {
        "name": "The One Family Rule",
        "body": "Source Sans 3 only. Hierarchy comes from weight (400/600/700) and size, never from a second face or a monospace display.",
        "section": "typography"
      },
      {
        "name": "The Tabular Figures Rule",
        "body": "`font-variant-numeric: tabular-nums` is set on the whole app. Numbers in tables right-align; minus signs are typographic (−), not hyphens.",
        "section": "typography"
      },
      {
        "name": "The Fixed Columns Rule",
        "body": "Status cells, what-if columns and model order never reorder or hide when values change. Changes are marked in place (teal cell, orange border), so before/after reading needs no hunting.",
        "section": "layout"
      },
      {
        "name": "The Paper Is Flat Rule",
        "body": "No card shadows, no lifted panels, no hover elevation. If something needs separating, use the panel tone or a rule.",
        "section": "elevation"
      }
    ],
    "dos": [
      "**Do** give every chart and table a numbered \"Figure n.m\" / \"Table n.m\" caption with sample, units, the check performed and \"Source:\" artifact path.",
      "**Do** number pages §1–§4 and subsections n.m, with the number in teal (#1E6F6A) ahead of the title.",
      "**Do** use orange (#C2410C) for default / raises-score and blue (#2B6CB0) for no-default / lowers-score, and nothing else.",
      "**Do** keep each model's colour and dash fixed across every figure; only the selected model is solid at 3.5px.",
      "**Do** share fixed 0–1 axes across comparable figures and keep column orders fixed; mark changes in place.",
      "**Do** label anything not backed by a saved artifact with the Awaiting integration block.",
      "**Do** set figures, tables and numbers in Source Sans 3 with tabular figures and typographic minus signs.",
      "**Do** force white plot and paper backgrounds on every Plotly figure."
    ],
    "donts": [
      "**Don't** build metric-card rows or captionless charts; the numbered caption is the unit of evidence.",
      "**Don't** add a dark theme; the paper stays light for projectors and laptops.",
      "**Don't** use teal, amber or the model colours to encode a class outcome, or orange and blue as decoration.",
      "**Don't** reuse model colours for partitions; partitions use the teal ramp (#C9D8D5, #7FA7A2, #1E6F6A) with ink labels below the bar, never on the fills.",
      "**Don't** add shadows to cards, panels or buttons; the client dot is the only lifted object.",
      "**Don't** introduce a second typeface, a monospace display face, or eyebrow labels above titles; stamps sit beside the title, not over it.",
      "**Don't** reorder or hide what-if or status columns when values change."
    ]
  }
}
```
