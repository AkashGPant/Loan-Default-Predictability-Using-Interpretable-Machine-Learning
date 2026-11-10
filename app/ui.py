"""Shared UI for the dashboard: cached artifacts, the Working Paper styling, and chart/figure helpers."""
import html
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

from src import config as C
from src.explain import explained_output, make_shap_explainer, shap_explain
from src.inference import load_bundle

INK, MUTED, RULE = "#1A1D21", "#5B6470", "#E3E6E8"
TEAL, DEFAULT, NO_DEFAULT = "#1E6F6A", "#C2410C", "#2B6CB0"
# Every model keeps one colour and one dash everywhere; the selected model is the only solid heavy line.
MODEL_STYLE = {"Logistic Regression": ("#6B7A99", "dot"), "Decision Tree (shallow)": ("#B7791F", "dash"),
               "Random Forest": (TEAL, "solid"), "XGBoost": ("#7B4FA0", "dashdot")}

pio.templates["paper"] = go.layout.Template(layout=dict(
    font=dict(family="'Source Sans 3', 'Source Sans Pro', sans-serif", size=14, color=INK),
    paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", hoverlabel=dict(font_family="'Source Sans 3', sans-serif"),
    xaxis=dict(gridcolor=RULE, linecolor="#C9D1CF", zerolinecolor="#C9D1CF", ticks="outside", tickcolor="#C9D1CF",
               automargin=True, title=dict(standoff=10)),
    yaxis=dict(gridcolor=RULE, linecolor="#C9D1CF", zerolinecolor="#C9D1CF", automargin=True, title=dict(standoff=10)),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(size=13)),
    margin=dict(l=10, r=16, t=40, b=10)))
pio.templates.default = "paper"

CSS = """
<style>
:root { --ink:#1A1D21; --muted:#5B6470; --teal:#1E6F6A; --rail:#123B3A; --panel:#F4F6F5;
        --default:#C2410C; --nodefault:#2B6CB0; --rule:#E3E6E8; }
html, body, [class*="st-"] { font-variant-numeric: tabular-nums; }
::selection { background:#CDE5E1; color:var(--ink); }
:focus-visible { outline:2px solid var(--teal) !important; outline-offset:2px; }
a { text-underline-offset:3px; }
.block-container { padding-top:2.2rem; max-width:1320px; }
h1, h2, h3 { letter-spacing:-0.01em; }
h2 { margin-top:2.4rem !important; padding-bottom:.35rem; border-bottom:1px solid var(--rule); }
.sec { color:var(--teal); margin-right:.45em; }
.titlerow { display:flex; align-items:center; justify-content:space-between; gap:.6rem 1.2rem; flex-wrap:wrap;
            padding-top:1.1rem; }
.titlerow h1 { margin:0 !important; padding:0 !important; }
.lead { color:var(--muted); font-size:1.05rem; max-width:72ch; margin:.3rem 0 .6rem; }
.stamps { display:flex; flex-wrap:wrap; gap:.5rem; }
.st-key-inputs-panel { background:var(--panel); border-radius:10px; padding:.85rem .75rem .5rem; }
.st-key-inputs-panel .react-aria-ComboBox [role="group"], .st-key-inputs-panel [data-baseweb="input"],
.st-key-inputs-panel [data-baseweb="input"] > div, .st-key-inputs-panel input,
.st-key-inputs-panel [data-testid="stNumberInputContainer"] button,
.st-key-inputs-panel [data-testid="stExpander"] details { background-color:#FFFFFF; }
.mobile-result { display:none; }
.split { display:flex; height:2.4rem; border-radius:6px; overflow:hidden; margin:.5rem 0 .4rem; }
.split-labels { display:flex; font-size:.88rem; color:var(--muted); }
.split-labels div { padding-right:.6rem; }
.split-labels b { display:block; color:var(--ink); font-size:1.05rem; }
.delta { font-size:1.05rem; font-weight:700; margin:.2rem 0 .8rem; }
.stamp { display:inline-block; font-size:.78rem; font-weight:700; letter-spacing:.06em; text-transform:uppercase;
         color:var(--teal); border:2px solid var(--teal); border-radius:4px; padding:.18rem .55rem; }
.stamp.warn { color:#8A4B12; border-color:#B7791F; }
.cap { color:#3B424A; font-size:.92rem; line-height:1.45; max-width:90ch; margin:.25rem 0 1.4rem; }
.cap b { color:var(--ink); }
.cap .src { color:var(--muted); white-space:nowrap; }
.scope { border:1px solid #D5DCDA; background:var(--panel); border-radius:8px; padding:.85rem 1rem;
         color:var(--ink); max-width:90ch; }
.awaiting { border:1px dashed #B7791F; border-radius:8px; padding:.7rem 1rem; color:#5E3A0E;
            background:#FFF8EC; font-size:.93rem; max-width:90ch; margin:.4rem 0 1rem; }
.awaiting b { letter-spacing:.04em; text-transform:uppercase; font-size:.78rem; margin-right:.4rem; }
.result { padding:0 0 .7rem; border-bottom:1px solid var(--rule); margin-bottom:.4rem; }
.prob { font-size:clamp(2.8rem, 6vw, 4rem); font-weight:700; line-height:1; letter-spacing:-0.02em; }
.prob-label { color:var(--muted); font-size:.95rem; margin-top:.35rem; }
.track { position:relative; height:14px; border-radius:7px; margin:1.3rem 0 .5rem; }
.thr { position:absolute; top:-9px; bottom:-9px; border-left:2px dashed var(--ink); }
.dot { position:absolute; top:-5px; width:24px; height:24px; margin-left:-12px; border-radius:50%;
       border:3px solid #fff; box-shadow:0 1px 3px rgba(0,0,0,.25); }
.ticks { display:flex; justify-content:space-between; color:var(--muted); font-size:.82rem; }
.verdict { font-size:1.15rem; font-weight:700; margin-top:.9rem; }
.verdict span { display:block; font-weight:400; font-size:.92rem; color:var(--muted); margin-top:.15rem; }
table.paper { border-collapse:collapse; width:100%; font-size:.93rem; margin:.2rem 0 .3rem; }
table.paper th { text-align:left; font-weight:600; color:var(--muted); border-bottom:2px solid var(--ink); padding:.4rem .6rem; }
table.paper td { border-bottom:1px solid var(--rule); padding:.4rem .6rem; vertical-align:top; }
table.paper td.num, table.paper th.num { text-align:right; }
table.paper td.changed { color:var(--teal); font-weight:700; background:#E8F2F0; }
.mk { display:inline-block; width:.8rem; height:.8rem; border-radius:50%; border:2px solid var(--teal);
      vertical-align:-.1rem; margin-right:.45rem; }
.mk.pass { background:var(--teal); }
.mk.fail { background:var(--default); border-color:var(--default); }
[data-testid="stSidebarNav"] span { font-size:1rem; }
[data-testid="stSidebarNavSeparator"] { border-color:#2C5A58; }
@media (max-width: 640px) { .block-container { padding-left:1rem; padding-right:1rem; }
  h1 { font-size:1.7rem !important; } .cap .src { white-space:normal; }
  .mobile-result { display:block; border:1px solid #D5DCDA; border-radius:8px; padding:.6rem .8rem; margin:.2rem 0 .4rem; }
  .mobile-result b { font-size:1.6rem; margin-right:.5rem; }
  .split-labels { flex-direction:column; gap:.3rem; } .split-labels div { flex:none !important; } }
</style>
"""


def apply_style():
    st.html(CSS)


@st.cache_resource
def get_bundle():
    return load_bundle()


@st.cache_resource
def get_shap():
    return make_shap_explainer(get_bundle())


@st.cache_data
def read_json(path):
    return json.loads(Path(path).read_text())


@st.cache_data
def read_csv(path):
    return pd.read_csv(path)


@st.cache_data
def shap_global():
    d = np.load(C.EXPLAIN_DIR / "shap_global.npz")
    return d["values"], d["base"], d["X"]


def need(path, cmd):
    """Stop the page with a recovery instruction when an offline artifact is missing."""
    if not Path(path).exists():
        st.error(f"This page needs `{Path(path).relative_to(C.ROOT).as_posix()}`, which has not been generated. "
                 f"Run `{cmd}` from the project root, then reload.")
        st.stop()


def esc(s):
    """Escape for HTML, then render `code` spans the way Markdown would."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(str(s)))


def page_header(sec, title, lead, stamps=()):
    marks = "".join(f'<span class="stamp{" warn" if w else ""}">{esc(t)}</span>' for t, w in stamps)
    st.html(f'<div class="titlerow"><h1><span class="sec">{sec}</span>{esc(title)}</h1>'
            f'<div class="stamps">{marks}</div></div><p class="lead">{esc(lead)}</p>')


def section(num, title):
    st.html(f'<h2><span class="sec">{num}</span>{esc(title)}</h2>')


def caption(label, text, source=None):
    """The signature move: every figure and table states what it shows, its sample, units and source."""
    src = f' <span class="src">Source: {esc(source)}</span>' if source else ""
    st.html(f'<p class="cap"><b>{esc(label)}</b> {esc(text)}{src}</p>')


def awaiting(what, how):
    st.html(f'<div class="awaiting"><b>Awaiting integration</b>{esc(what)} <br><span>{esc(how)}</span></div>')


def chart(fig, height=None):
    # explicit: Streamlit ignores plotly's default template and repaints an unset plot background with the theme panel
    fig.update_layout(template="paper", plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF")
    if height:
        fig.update_layout(height=height)
    st.plotly_chart(fig, use_container_width=True, theme=None, config={"displayModeBar": False, "responsive": True})


def html_table(headers, rows, num_cols=(), cell_class=None):
    """Plain semantic table; cell_class(r, c) can return 'changed' to accent a cell without moving columns."""
    head = "".join(f'<th{" class=\"num\"" if i in num_cols else ""}>{esc(h)}</th>' for i, h in enumerate(headers))
    body = ""
    for r, row in enumerate(rows):
        cells = ""
        for c, v in enumerate(row):
            cls = " ".join(x for x in ["num" if c in num_cols else "", cell_class(r, c) if cell_class else ""] if x)
            cells += f'<td class="{cls}">{v}</td>'
        body += f"<tr>{cells}</tr>"
    st.html(f'<div style="overflow-x:auto"><table class="paper"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')


def show_value(col, v):
    if col in C.CATEGORICAL:
        return f"{int(v)} · {C.CATEGORY_LABELS[col].get(int(v), 'unknown')}"
    if col in C.PAY_STATUS:
        return {-2: "−2 · undocumented", -1: "−1 · paid duly", 0: "0 · undocumented"}.get(
            int(v), f"{int(v)} mo. late")
    return f"{int(v):,}"


def unit_info(units):
    if units == "probability":
        return 100, "percentage points of predicted default probability"
    return 1, "log-odds (not probability points)"


def explain_client(bundle, client):
    explainer, units = get_shap()
    base, vals = shap_explain(bundle, explainer, [client])
    out = float(explained_output(bundle, [client], units)[0])
    return float(base[0]), vals[0], out, units


def short_value(col, v):
    """Compact value for chart labels: 'PAY_0 = 1 mo. late', 'BILL_AMT1 = −150'."""
    v = int(v)
    if col in C.PAY_STATUS:
        return {-2: "−2", -1: "−1 (duly)", 0: "0"}.get(v, f"{v} mo. late")
    if col in C.CATEGORICAL:
        return f"{v} ({C.CATEGORY_LABELS[col].get(v, '?')})"
    return f"{v:,}".replace("-", "−")


def waterfall(base, contrib, final, units, client, top=8):
    scale, unit_label = unit_info(units)
    order = np.argsort(-np.abs(contrib))
    keep, rest = order[:top], order[top:]
    names = [f"{C.FEATURES[i]} = {short_value(C.FEATURES[i], client[C.FEATURES[i]])}" for i in keep]
    hover = [C.DESCRIPTIONS[C.FEATURES[i]][0] for i in keep]
    vals = [contrib[i] * scale for i in keep]
    if len(rest):
        names.append(f"{len(rest)} other features")
        hover.append("sum of the remaining contributions")
        vals.append(contrib[rest].sum() * scale)
    names, vals, hover = names[::-1], vals[::-1], hover[::-1]
    fig = go.Figure(go.Waterfall(
        orientation="h", measure=["absolute"] + ["relative"] * len(vals) + ["total"],
        y=["Reference"] + names + ["This client"], x=[base * scale] + vals + [final * scale],
        text=[f"{base * scale:.1f}"] + [f"{v:+.1f}".replace("-", "−") for v in vals] + [f"{final * scale:.1f}"],
        # inside when it fits, so labels never collide with axis names; the client total always reads outside
        textposition=["inside"] + ["auto"] * len(vals) + ["outside"], insidetextanchor="middle", cliponaxis=False,
        hovertext=["mean output over the training background"] + hover + ["model output shown above"],
        hovertemplate="<b>%{y}</b><br>%{hovertext}<br>%{text}<extra></extra>",
        increasing={"marker": {"color": DEFAULT}}, decreasing={"marker": {"color": NO_DEFAULT}},
        totals={"marker": {"color": "#5B6470"}}, connector={"line": {"color": "#C9D1CF", "width": 1}}))
    fig.update_layout(height=80 + 27 * (len(vals) + 2), showlegend=False, margin=dict(l=10, r=40, t=8, b=10),
                      xaxis=dict(title="percentage points (pp)" if units == "probability" else unit_label,
                                 rangemode="tozero"), yaxis=dict(automargin=True))
    return fig


def probability_scale(p, thr):
    """0–100 track: blue below the threshold, orange above, dashed threshold tick, the client's dot."""
    colour = DEFAULT if p >= thr else NO_DEFAULT
    return (f'<div class="track" style="background:linear-gradient(90deg,#DCE6F2 0 {thr * 100:.1f}%,'
            f'#F6DCCD {thr * 100:.1f}% 100%)" role="img" aria-label="Probability {p:.1%} against threshold {thr:.1%}">'
            f'<span class="thr" style="left:{thr * 100:.1f}%"></span>'
            f'<span class="dot" style="left:{p * 100:.1f}%;background:{colour}"></span></div>'
            f'<div class="ticks"><span>0%</span><span>threshold {thr:.1%}</span><span>100%</span></div>')


def model_line(fig, name, x, y, selected):
    colour, dash = MODEL_STYLE.get(name, (MUTED, "solid"))
    fig.add_scatter(x=x, y=y, name=name + (" (selected)" if selected else ""), mode="lines",
                    line=dict(color=colour, dash=dash, width=3.5 if selected else 2))
