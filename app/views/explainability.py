"""§4 Explainability Lab: global SHAP, permutation importance, PDP/ICE, interpretable baselines, reliability pilot."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import ui
from src import config as C

ui.need(C.EXPLAIN_DIR / "global_meta.json", "python -m src.explain")
gm = ui.read_json(C.EXPLAIN_DIR / "global_meta.json")
scale, unit_label = ui.unit_info(gm["shap_units"])

ui.page_header("§4", "Explainability Lab",
               f"How the frozen {gm['model']} behaves across many clients, which explanations are intrinsic to the "
               "simpler baselines, and how stable the explanations themselves are.",
               [("Associations, not causes", False), ("Reliability: prototype pilot", True)])

t_shap, t_perm, t_pdp, t_base, t_rel = st.tabs(["4.1 Global SHAP", "4.2 Permutation importance", "4.3 PDP & ICE",
                                                "4.4 Interpretable baselines", "4.5 Reliability pilot"])

with t_shap:
    vals, _, X = ui.shap_global()
    imp = np.abs(vals).mean(0) * scale
    order = np.argsort(imp)
    fig = go.Figure(go.Bar(x=imp[order], y=[C.FEATURES[i] for i in order], orientation="h", marker_color=ui.TEAL,
                           hovertext=[C.DESCRIPTIONS[C.FEATURES[i]][0] for i in order]))
    fig.update_layout(xaxis_title="mean |SHAP| (pp)" if scale == 100 else "mean |SHAP|", yaxis=dict(automargin=True))
    a, b = st.columns([2, 3], gap="large")
    with a:
        ui.chart(fig, height=620)
        ui.caption("Figure 4.1", f"Mean absolute SHAP contribution per original feature over {len(vals)} clients, "
                   f"in {unit_label} (pp); one-hot columns summed back.", "artifacts/explanations/shap_global.npz")
    with b:
        top = np.argsort(-np.abs(vals).mean(0))[:14][::-1]
        rng = np.random.default_rng(C.SEED)  # fixed jitter so the figure is identical on every load
        swarm = go.Figure()
        for row, i in enumerate(top):
            rank = pd.Series(X[:, i]).rank(pct=True).to_numpy()  # colour = value percentile within the feature
            swarm.add_scatter(
                x=vals[:, i] * scale, y=row + rng.uniform(-0.32, 0.32, len(rank)), mode="markers", showlegend=False,
                customdata=X[:, i], hovertemplate=f"{C.FEATURES[i]} = %{{customdata:,}}<br>%{{x:+.1f}}<extra></extra>",
                marker=dict(size=5, opacity=0.8, color=rank, cmin=0, cmax=1, showscale=row == len(top) - 1,
                            colorscale=[[0, ui.NO_DEFAULT], [0.5, "#D9D2C9"], [1, ui.DEFAULT]],
                            colorbar=dict(title="value", tickvals=[0, 1], ticktext=["low", "high"], thickness=10)))
        swarm.update_layout(xaxis=dict(title="SHAP value (pp)" if scale == 100 else "SHAP value", zeroline=True,
                                       zerolinecolor="#A0A8B0"),
                            yaxis=dict(tickvals=list(range(len(top))), ticktext=[C.FEATURES[i] for i in top],
                                       showgrid=False, automargin=True))
        ui.chart(swarm, height=620)
        ui.caption("Figure 4.2", f"Top {len(top)} features. Each dot is one client: position = how far that feature moved the score from the "
                   "background mean; colour = the feature's value (orange high, blue low). Ranks inputs for this "
                   f"predictor and reference sample, not universal drivers. Background: {gm['background']}; maximum "
                   f"reconstruction error {gm['shap_reconstruction_max_abs_error']:.0e}.",
                   "artifacts/explanations/shap_global.npz")

with t_perm:
    pi = ui.read_csv(C.EXPLAIN_DIR / "permutation_importance.csv").iloc[::-1]
    fig = go.Figure(go.Bar(x=pi.ap_drop_mean, y=pi.feature, orientation="h", marker_color=ui.TEAL,
                           error_x=dict(type="data", array=pi.ap_drop_sd, color=ui.INK, thickness=1.2),
                           hovertext=pi.description))
    fig.update_layout(xaxis_title="drop in average precision when shuffled (± SD)", yaxis=dict(automargin=True))
    ui.chart(fig, height=620)
    ui.caption("Figure 4.3", f"Repeated permutation importance: {gm['permutation']}. Correlated inputs such as the "
               "six bill amounts can stand in for each other, so each may look unimportant alone.",
               "artifacts/explanations/permutation_importance.csv")

with t_pdp:
    pdp = ui.read_json(C.EXPLAIN_DIR / "pdp_ice.json")
    f = st.segmented_control("Feature", list(pdp), default=list(pdp)[0], key="pdp_feature") or list(pdp)[0]
    d = pdp[f]
    fig = go.Figure()
    for curve in d["ice"]:
        fig.add_scatter(x=d["grid"], y=curve, mode="lines", line=dict(color="rgba(91,100,112,.22)", width=1),
                        showlegend=False, hoverinfo="skip")
    fig.add_scatter(x=d["grid"], y=d["average"], mode="lines", name="PDP (average)", line=dict(color=ui.DEFAULT, width=4))
    obs = np.array(d["observed"])
    obs = obs[(obs >= min(d["grid"])) & (obs <= max(d["grid"]))]
    fig.add_scatter(x=obs, y=np.full(len(obs), -0.03), mode="markers", name="observed values",
                    marker=dict(symbol="line-ns-open", size=10, color=ui.TEAL))
    fig.update_layout(xaxis_title=f"{f} · {C.DESCRIPTIONS[f][0]} ({C.DESCRIPTIONS[f][1]})",
                      yaxis=dict(title="predicted default probability", range=[-0.06, 1]))
    ui.chart(fig, height=460)
    ui.caption("Figure 4.4", f"Partial dependence (orange) and 60 ICE curves (grey) for {f}: each grey line is one "
               "client's predicted probability as only this input changes. Holding correlated inputs fixed can "
               f"create profiles that never occur; this is model behaviour, not an intervention. {gm['pdp_rows']}.",
               "artifacts/explanations/pdp_ice.json")

with t_base:
    im = ui.read_json(C.RESULTS_DIR / "interpretable_models.json")
    a, b = st.columns([1, 1], gap="large")
    with a:
        st.markdown("**Logistic regression coefficients**")
        co = pd.DataFrame(im["logistic_coefficients"])
        st.dataframe(pd.DataFrame({"Column": co.column, "Coefficient": co.coefficient_per_sd_or_indicator,
                                   "Meaning": co.description}), hide_index=True, use_container_width=True, height=440,
                     column_config={"Coefficient": st.column_config.NumberColumn(format="%+.3f")})
        ui.caption("Table 4.1", im["logistic_note"] + f" Intercept {im['logistic_intercept']:.3f}.",
                   "results/interpretable_models.json")
    with b:
        st.markdown("**Shallow decision tree rules**")
        st.code(im["tree_rules"], language="text", height=440)
        ui.caption("Table 4.2", im["tree_note"] + " Thresholds are in original units.", "results/interpretable_models.json")

with t_rel:
    path = C.RESULTS_DIR / "stability" / "summary.json"
    if not path.exists():
        ui.awaiting("The explanation-reliability pilot has not been run.", "Run `python -m src.stability` (about 6–8 min).")
    else:
        s = ui.read_json(path)
        pc = ui.read_csv(C.RESULTS_DIR / "stability" / "per_client.csv")
        st.markdown(f"**Protocol.** {s['cohort']}. " + s["protocol"].replace("\n", " ").replace("- ", "• "))
        names = {"treeshap_identical_config_x10": "TreeSHAP, identical configuration × 10 (determinism control)",
                 "shap_5_backgrounds": "TreeSHAP, 5 different backgrounds (reference sensitivity)",
                 "lime_2000_x10_seeds": "LIME, 2,000 samples × 10 seeds",
                 "lime_2000_same_clients_as_5000": "LIME, 2,000 samples × 10 seeds (same 10 clients)",
                 "lime_5000_x10_seeds": "LIME, 5,000 samples × 10 seeds (10 clients)",
                 "lime_seed0_vs_treeshap": "LIME seed 0 vs TreeSHAP (cross-method)"}
        ui.html_table(["Comparison", "Mean top-5 Jaccard", "95% CI over clients", "Min", "Clients"],
                      [[ui.esc(names[k]), f"{v['mean']:.3f}", f"{v['ci95_over_clients'][0]:.3f}–{v['ci95_over_clients'][1]:.3f}",
                        f"{v['min']:.3f}", v["clients"]] for k, v in ((k, s["top5_jaccard"][k]) for k in names)],
                      num_cols=(1, 2, 3, 4))
        ui.caption("Table 4.3", "Top-5 feature overlap (1 = identical sets), averaged within each client first.",
                   "results/stability/summary.json")
        fig = go.Figure()
        for col, nm in [("treeshap_repeat_top5", "TreeSHAP repeat"), ("shap_background_top5", "SHAP backgrounds"),
                        ("lime2000_top5", "LIME 2,000"), ("lime5000_top5", "LIME 5,000"), ("lime_vs_shap_top5", "LIME vs SHAP")]:
            fig.add_box(y=pc[col].dropna(), name=nm, boxpoints="all", jitter=0.45, pointpos=0, marker_size=5,
                        line_color=ui.TEAL, fillcolor="rgba(30,111,106,.10)", marker_color=ui.INK)
        fig.update_layout(yaxis=dict(title="per-client mean top-5 Jaccard", range=[0, 1.05]), showlegend=False)
        ui.chart(fig, height=420)
        r, fid = s["runtime_s"], s["lime_fidelity"]
        ui.caption("Figure 4.5", "Distribution over clients (each point = one client). Identical-configuration TreeSHAP "
                   "is deterministic, which is not the same as robust; changing the background is a separate "
                   f"question. Sign agreement among shared top-5 features: LIME {s['sign_agreement_top5']['lime_2000']:.3f}, "
                   f"SHAP backgrounds {s['sign_agreement_top5']['shap_backgrounds']:.3f}.", "results/stability/per_client.csv")
        ui.html_table(["Method", "Median runtime", "p95 runtime", "Median |model − surrogate|", "Median local R²"], [
            ["LIME, 2,000 samples", f"{r['lime_2000']['median']:.2f} s", f"{r['lime_2000']['p95']:.2f} s",
             f"{fid['2000']['median_abs_model_minus_surrogate']:.3f}", f"{fid['2000']['median_local_r2']:.2f}"],
            ["LIME, 5,000 samples", f"{r['lime_5000']['median']:.2f} s", f"{r['lime_5000']['p95']:.2f} s",
             f"{fid['5000']['median_abs_model_minus_surrogate']:.3f}", f"{fid['5000']['median_local_r2']:.2f}"],
            ["TreeSHAP, 200-row background", f"{r['treeshap_per_client']['median']:.2f} s",
             f"{r['treeshap_per_client']['p95']:.2f} s", "exact (reconstruction check)", "—"]], num_cols=(1, 2, 3, 4))
        ui.caption("Table 4.4", f"Cost and LIME local fidelity on {s['machine']['processor'] or s['machine']['platform']}.",
                   "results/stability/summary.json")
        ui.awaiting("Final-test replication of the stability pilot.", "The pilot ran on a policy-validation cohort only.")
        a, b = st.columns(2)
        a.download_button("Download per-client results (CSV)", (C.RESULTS_DIR / "stability" / "per_client.csv").read_bytes(),
                          "stability_per_client.csv", "text/csv", use_container_width=True)
        b.download_button("Download summary (JSON)", path.read_bytes(), "stability_summary.json", "application/json",
                          use_container_width=True)
