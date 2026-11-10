"""§2 Analyze Client: validated inputs, probability vs threshold, SHAP, on-demand LIME, what-if, report."""
import hashlib
import json
import re
from datetime import datetime, timezone

import plotly.graph_objects as go
import streamlit as st

import ui
from src import config as C
from src.explain import lime_explain
from src.inference import predict_proba, validate

bundle = ui.get_bundle()
meta, schema, THR = bundle["meta"], bundle["schema"], bundle["meta"]["threshold"]
examples = ui.read_csv(C.RELEASE_DIR / "example_clients.csv").set_index("example")


def risk_text(p):
    return "Flagged: higher experimental risk" if p >= THR else "Not flagged: lower experimental risk"


def client_form(prefix, base):
    """Editable 22-field form, prefilled from `base`. Free entry on purpose: validate() explains bad values."""
    v = {}
    a, b = st.columns(2)
    v["LIMIT_BAL"] = a.number_input("Credit limit (NT$)", value=int(base["LIMIT_BAL"]), step=10000,
                                    key=prefix + "LIMIT_BAL", help=C.DESCRIPTIONS["LIMIT_BAL"][0])
    v["AGE"] = b.number_input("Age (years)", value=int(base["AGE"]), step=1, key=prefix + "AGE")
    for col, box in zip(C.CATEGORICAL, (a, b)):
        opts = schema[col]["allowed"]
        v[col] = box.selectbox(C.DESCRIPTIONS[col][0].split(" (")[0], opts, index=opts.index(int(base[col])),
                               key=prefix + col, format_func=lambda x, col=col: ui.show_value(col, x))
    st.markdown("**Repayment status, Sep → Apr 2005**", help=C.PAY_STATUS_NOTE)
    grid = st.columns(2) + st.columns(2) + st.columns(2)  # two per row so the code glosses fit
    for box, col, month in zip(grid, C.PAY_STATUS, C.HIST_MONTHS):
        v[col] = box.selectbox(f"{month} · {col}", list(range(-2, 10)), index=int(base[col]) + 2, key=prefix + col,
                               format_func=lambda x: {-2: "−2 undoc.", -1: "−1 paid duly", 0: "0 undoc."}.get(
                                   x, f"{x} mo. late"))
    late = [col for col in C.PAY_STATUS if v[col] > 0]  # mark late months in their fixed cells
    if late:
        st.html("<style>" + ",".join(f'.st-key-{prefix}{c} .react-aria-ComboBox [role="group"]' for c in late)
                + "{border:2px solid #C2410C !important;}</style>")
    with st.expander("Bill and payment amounts (NT$, Sep → Apr 2005)"):
        st.caption("Bills may be negative (credit balance). Payments must be zero or more.")
        bills, pays = st.columns(2)
        for month, bcol, pcol in zip(C.HIST_MONTHS, C.BILL_AMTS, C.PAY_AMTS):
            v[bcol] = bills.number_input(f"Bill, {month}", value=int(base[bcol]), step=1000, key=prefix + bcol)
            v[pcol] = pays.number_input(f"Payment, {month}", value=int(base[pcol]), step=1000, key=prefix + pcol)
    return v


def clean_term(t):
    """'LIMIT_BAL <= 50000.00' -> 'LIMIT_BAL ≤ 50,000'."""
    t = t.replace("<=", "≤").replace(">=", "≥")
    return re.sub(r"-?\d+\.\d+", lambda m: f"{float(m.group()):,.0f}".replace("-", "−"), t)


def lime_fidelity(r):
    if r["abs_difference"] <= 0.02 and r["local_r2"] >= 0.5:
        return "High"
    return "Moderate" if r["abs_difference"] <= 0.05 and r["local_r2"] >= 0.2 else "Low"


def report_payload(client, p, base, contrib, out, units, lime_res, source):
    order = (-abs(contrib)).argsort()
    return {
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "disclaimer": C.SCOPE_NOTE,
        "model_version": meta["model_version"], "model": meta["selected_model"],
        "dataset_sha256": meta["dataset"]["xls_sha256"], "input_source": source,
        "inputs": {k: int(x) for k, x in client.items()}, "estimated_default_probability": p,
        "threshold": THR, "threshold_rule": meta["threshold_rule"], "classification": risk_text(p),
        "explanation": {"method": "TreeSHAP (interventional)" if units == "probability" else "Linear SHAP",
                        "units": ui.unit_info(units)[1], "reference_value": base, "explained_output": out,
                        "reconstruction_error": float(abs(base + contrib.sum() - out)),
                        "background": f"{meta['background_size']} model-development rows, seed {meta['seed']}",
                        "top_contributions": [{"feature": C.FEATURES[i], "value": int(client[C.FEATURES[i]]),
                                               "contribution": float(contrib[i])} for i in order[:10]]},
        "lime": None if lime_res is None else {k: lime_res[k] for k in [
            "seed", "num_samples", "kernel_width", "model_probability", "surrogate_probability",
            "abs_difference", "local_r2"]} | {"top_terms": [[t, float(w)] for t, w in lime_res["conditions"][:5]]},
    }


def report_html(r):
    e = ui.esc
    rows = "".join(f"<tr><td>{e(C.label(k))}</td><td>{e(ui.show_value(k, x))}</td></tr>" for k, x in r["inputs"].items())
    contrib = "".join(f"<tr><td>{e(C.label(c['feature']))}</td><td>{c['contribution'] * 100:+.2f}</td></tr>"
                      for c in r["explanation"]["top_contributions"])
    lime = ""
    if r["lime"]:
        L = r["lime"]
        lime = (f"<h2>LIME check (seed {L['seed']}, {L['num_samples']} samples)</h2><p>Model {L['model_probability']:.4f} · "
                f"surrogate {L['surrogate_probability']:.4f} · |difference| {L['abs_difference']:.4f} · local R² "
                f"{L['local_r2']:.3f}</p><ul>" + "".join(f"<li>{e(t)}: {w:+.4f}</li>" for t, w in L["top_terms"]) + "</ul>")
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Prediction report</title>
<style>body{{font-family:'Source Sans 3',Arial,sans-serif;max-width:780px;margin:2rem auto;color:#1A1D21;line-height:1.45}}
h1{{font-size:1.6rem}}h2{{font-size:1.1rem;border-bottom:1px solid #E3E6E8;padding-bottom:.3rem;margin-top:1.6rem}}
table{{border-collapse:collapse;width:100%}}td{{border-bottom:1px solid #E3E6E8;padding:4px 8px}}
.scope{{border:1px solid #D5DCDA;background:#F4F6F5;padding:10px;border-radius:6px}}</style></head><body>
<h1>Credit-card default research estimate</h1><p class="scope">{e(r['disclaimer'])}</p>
<p>Generated {r['generated_utc']} · {e(r['model'])} ({r['model_version']}) · dataset SHA-256 {r['dataset_sha256'][:16]}… ·
input: {e(r['input_source'])}</p>
<h2>Result</h2><p><b>Estimated probability of default next month: {r['estimated_default_probability']:.2%}</b><br>
Experimental threshold {r['threshold']:.2%} ({e(r['threshold_rule'])})<br>{e(r['classification'])}</p>
<h2>Inputs</h2><table>{rows}</table>
<h2>SHAP explanation</h2><p>{e(r['explanation']['method'])}; contributions in {e(r['explanation']['units'])};
reference {r['explanation']['reference_value'] * 100:.2f}; background {e(r['explanation']['background'])};
reconstruction error {r['explanation']['reconstruction_error']:.1e}.</p><table>{contrib}</table>{lime}
<p><i>Contributions describe associations in this model's output relative to the reference sample, not causal effects
and not advice.</i></p></body></html>"""


ui.page_header("§2", "Analyze Client",
               "Pick a held-out client or edit any field. The probability, threshold decision and explanation update together.",
               [(f"Frozen · {meta['selected_model']} · threshold {THR:.1%}", False)])

mobile_result = st.empty()  # filled below; CSS shows it only under 640px so a phone sees the result first
left, right = st.columns([5, 7], gap="large")
with left, st.container(key="inputs-panel"):
    ex_name = st.selectbox("Example client (de-identified, held-out final test)", list(examples.index),
                           format_func=lambda e: f"{e} · recorded score {examples.offline_probability[e]:.1%}")
    ex = examples.loc[ex_name]
    original = {c: int(ex[c]) for c in C.FEATURES}
    resets = st.session_state.setdefault("resets", 0)
    client = client_form(f"c{resets}_{ex_name.replace(' ', '')}_", ex)  # keys become CSS classes: no spaces
    edited = [c for c in C.FEATURES if int(client[c]) != original[c]]
    errors, warnings = validate(bundle, client)
    if errors:
        st.error("**Fix these inputs to see a prediction:**\n\n" + "\n".join(f"- {e}" for e in errors))
    else:
        st.html(f'<p style="color:#1E6F6A;font-weight:600;margin:.2rem 0"><span class="mk pass"></span>'
                f'{len(C.FEATURES)} of {len(C.FEATURES)} fields valid'
                + (f" · {len(warnings)} flag{'s' * (len(warnings) != 1)}" if warnings else " · within training ranges")
                + "</p>")
        for w in warnings:
            st.warning(w)
    if edited and st.button(f"Reset {len(edited)} edited field{'s' * (len(edited) != 1)} to recorded values"):
        st.session_state["resets"] += 1
        st.rerun()

if errors:
    with right:
        st.info("The result and explanation appear here once every input is valid.")
    st.stop()

p = float(predict_proba(bundle, [client])[0])
base, contrib, out, units = ui.explain_client(bundle, client)
scale, unit_label = ui.unit_info(units)
mobile_result.html(f'<div class="mobile-result"><b style="color:{ui.DEFAULT if p >= THR else ui.NO_DEFAULT}">'
                   f"{p:.1%}</b>{risk_text(p)} · threshold {THR:.1%}<br><small>Explanation below the inputs.</small></div>")
with right:
    if edited:
        outcome = f"Edited profile ({len(edited)} field{'s' * (len(edited) != 1)} changed); no recorded outcome."
    else:
        outcome = (f"Recorded outcome: {'default' if ex.actual_default else 'no default'} · "
                   f"{'classified correctly' if (p >= THR) == bool(ex.actual_default) else 'misclassified'}")
    st.html(f'<div class="result"><div class="prob">{p:.1%}</div>'
            f'<div class="prob-label">Estimated probability of default next month (October 2005)</div>'
            + ui.probability_scale(p, THR)
            + f'<p class="verdict" style="color:{ui.DEFAULT if p >= THR else ui.NO_DEFAULT}">{risk_text(p)}'
              f"<span>{ui.esc(outcome)}</span></p></div>")
    ui.chart(ui.waterfall(base, contrib, out, units, client))
    ui.caption("Figure 2.1", f"Local SHAP contributions for this client, in {unit_label}. Reference "
               f"{base * scale:.1f} (mean output over {meta['background_size']} training rows) + contributions "
               f"{contrib.sum() * scale:+.1f}".replace("-", "−") + f" = {out * scale:.1f}; reconstruction error {abs(base + contrib.sum() - out):.0e}. "
               "Orange raises, blue lowers the score. Associations in this model, not causes.",
               f"{meta['model_version']}.joblib")

tab_lime, tab_whatif, tab_report = st.tabs(["2.2 LIME check", "2.3 What-if vs recorded", "2.4 Report"])
with tab_lime:
    st.markdown("A second, sampling-based explanation of the same probability. Run it on demand; change the seed to "
                "see how much it varies.")
    a, b, c = st.columns([1, 1, 2], vertical_alignment="bottom")
    seed = a.number_input("Seed", value=0, step=1, min_value=0)
    n = b.selectbox("Perturbation samples", [2000, 5000])
    key = hashlib.md5(json.dumps(client | {"s": int(seed), "n": int(n)}, default=int).encode()).hexdigest()
    if c.button("Run LIME explanation", type="primary"):
        with st.spinner("Fitting a local surrogate around this client…"):
            st.session_state["lime"] = (key, lime_explain(bundle, client, seed=int(seed), num_samples=int(n)))
    lime_res = st.session_state["lime"][1] if st.session_state.get("lime", (None,))[0] == key else None
    if lime_res is None:
        st.caption("Not run for the current inputs yet (about 0.3–0.5 s).")
    else:
        ui.html_table(["Model probability", "Surrogate approximation", "|Difference|", "Local R²", "Local fidelity"],
                      [[f"{lime_res['model_probability']:.1%}", f"{lime_res['surrogate_probability']:.1%}",
                        f"{lime_res['abs_difference'] * 100:.1f} pp", f"{lime_res['local_r2']:.2f}",
                        f"<b>{lime_fidelity(lime_res)}</b>"]], num_cols=(0, 1, 2, 3))
        ui.caption("Table 2.2", "How closely LIME's local linear surrogate reproduces the model's probability for this "
                   "client.", "computed live")
        terms = [(clean_term(t), w) for t, w in lime_res["conditions"][:5][::-1]]
        fig = go.Figure(go.Bar(x=[w for _, w in terms], y=[t for t, _ in terms], orientation="h",
                               marker_color=[ui.DEFAULT if w > 0 else ui.NO_DEFAULT for _, w in terms]))
        fig.update_layout(xaxis_title="surrogate weight (not comparable to SHAP values)", yaxis=dict(automargin=True))
        ui.chart(fig, height=260)
        ui.caption("Figure 2.2", f"Top five LIME terms for the default class. Seed {lime_res['seed']}, "
                   f"{lime_res['num_samples']:,} samples, kernel width {lime_res['kernel_width']:.2f}, quartile "
                   f"discretisation, {lime_res['runtime_s']:.2f} s. Fidelity: High = |diff| ≤ 0.02 and R² ≥ 0.5; "
                   "Moderate = |diff| ≤ 0.05 and R² ≥ 0.2; otherwise Low.", "computed live")

with tab_whatif:
    st.markdown("Edit fields on the left; this compares your profile with the recorded client. It shows how "
                "**this model's score** responds, not what would happen if a real client changed.")
    p0 = float(examples.offline_probability[ex_name]) if not edited else float(predict_proba(bundle, [original])[0])
    d = (p - p0) * 100
    colour = ui.DEFAULT if d > 0 else ui.NO_DEFAULT if d < 0 else ui.MUTED
    st.html(f'<p class="delta">Recorded client {p0:.1%} → your profile {p:.1%} '
            f'<span style="color:{colour}">({d:+.1f} pp)</span>'.replace("-", "−")
            + f'<span style="font-weight:400;color:{ui.MUTED}"> · threshold {THR:.1%} · '
              f"{risk_text(p0).split(':')[0].lower()} → {risk_text(p).split(':')[0].lower()}</span></p>")
    rows = [[f"<b>{c}</b>", ui.esc(C.DESCRIPTIONS[c][0]), ui.esc(ui.show_value(c, original[c])),
             ui.esc(ui.show_value(c, client[c]))] for c in C.FEATURES]
    changed = {C.FEATURES.index(c) for c in edited}
    ui.html_table(["Field", "Meaning", "Recorded", "Your profile"], rows, num_cols=(2, 3),
                  cell_class=lambda r, c: "changed" if c == 3 and r in changed else "")
    ui.caption("Table 2.1", f"All {len(C.FEATURES)} inputs in fixed order; changed values in teal "
               f"({len(edited)} changed). Out-of-range and implausible values are flagged beside the form.")

with tab_report:
    payload = report_payload(client, p, base, contrib, out, units, lime_res, "edited" if edited else ex_name)
    st.markdown("A record of this prediction: inputs, probability, threshold, model version and explanation "
                "metadata. The HTML version prints cleanly from the browser.")
    a, b = st.columns(2)
    a.download_button("Download report (JSON)", json.dumps(payload, indent=2, default=float),
                      "prediction_report.json", "application/json", use_container_width=True)
    b.download_button("Download printable report (HTML)", report_html(payload), "prediction_report.html",
                      "text/html", use_container_width=True)
