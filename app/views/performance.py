"""§3 Model Performance: development, policy validation and final test kept separate."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import ui
from src import config as C

meta = ui.get_bundle()["meta"]
ui.need(C.RESULTS_DIR / "evaluation_summary.json", "python -m src.train")
ev = ui.read_json(C.RESULTS_DIR / "evaluation_summary.json")
SEL = ev["selected_model"]
PART = {"policy_val": "policy validation", "final_test": "final test"}

ui.page_header("§3", "Model Performance",
               f"{SEL} was selected on policy-validation average precision and frozen with threshold "
               f"{meta['threshold']:.3f} before the final test was scored. Each partition is reported on its own.",
               [("Selected on policy validation", False), ("Final test evaluated once", False)])


def metrics_df(rows, prefix):
    cols = {"model": "Model", "average_precision": "AP", "roc_auc": "ROC-AUC", "brier": "Brier", "ece": "ECE",
            f"{prefix}_threshold": "Threshold", f"{prefix}_precision": "Precision", f"{prefix}_recall": "Recall",
            f"{prefix}_f1": "F1", f"{prefix}_balanced_accuracy": "Bal. acc.", f"{prefix}_flag_rate": "Flag rate"}
    df = pd.json_normalize(rows)[list(cols)].rename(columns=cols)
    df["Model"] = [m + (" ★ selected" if m == SEL else "") for m in df.Model]
    return df


def table(df):
    st.dataframe(df, hide_index=True, use_container_width=True,
                 column_config={c: st.column_config.NumberColumn(format="%.3f") for c in df.columns
                                if df[c].dtype.kind == "f"})


ui.section("3.1", "Development: 3-fold cross-validation (64%)")
dev = pd.DataFrame(ev["dev_cv"])
dev_df = pd.DataFrame({"Model": dev.model, "Configs": dev.configs_tried, "Fits": dev.fits,
                       "Search time (s)": dev.runtime_s, "AP mean": dev.cv_ap_mean, "AP SD": dev.cv_ap_sd,
                       "ROC-AUC": dev.cv_auc_mean, "Brier": dev.cv_brier_mean})
table(dev_df)
ui.caption("Table 3.1", "Best configuration per model on the shared stored folds; mean and SD over 3 folds. Tuning "
           "scores are optimistic development estimates.", "results/dev_cv_results.csv")
with st.expander("Class-weighting ablation (reported, not used for selection)"):
    ab = pd.DataFrame(ev["class_weight_ablation"])
    table(pd.DataFrame({"Model": ab.model, "Weighted AP": ab.cv_ap_mean, "Unweighted AP": ab.unweighted_cv_ap_mean,
                        "Weighted Brier": ab.cv_brier_mean, "Unweighted Brier": ab.unweighted_cv_brier_mean}))
    st.caption("Weighting barely moves AP and worsens the Brier score, so models are trained unweighted and "
               "imbalance is handled by the threshold.")

ui.section("3.2", "Policy validation (16%): selection set")
table(metrics_df(ev["policy_val"], "at_selected"))
ui.caption("Table 3.2", f"{ev['policy_val'][0]['n']:,} clients, {ev['policy_val'][0]['defaults']:,} defaults. "
           "Threshold metrics use each model's own F1-maximising threshold.", "results/policy_val_results.csv")

ui.section("3.3", "Final test (20%): evaluated once, after freezing")
table(metrics_df(ev["final_test"], "at_selected"))
d = ev["test_ap_diff_selected_minus_logistic"]
ui.caption("Table 3.3", f"{ev['final_test'][0]['n']:,} clients, {ev['final_test'][0]['defaults']:,} defaults. "
           f"AP difference {SEL} − Logistic Regression: {d['mean_diff']:+.3f} (paired bootstrap 95% CI "
           f"{d['ci95'][0]:+.3f} to {d['ci95'][1]:+.3f}). XGBoost's marginally higher test AP did not change the "
           "frozen selection.", "results/final_test_results.csv")
with st.expander("Final-test metrics at the default 0.5 threshold"):
    table(metrics_df(ev["final_test"], "at_0.5"))

ui.section("3.4", "Curves and calibration")
part = st.segmented_control("Partition", list(PART), default="final_test", format_func=PART.get,
                            key="curve_part") or "final_test"
cv, prev = ev["curves"][part], ev[part][0]["prevalence"]


def curves(kind):
    fig = go.Figure()
    for name, c in cv.items():
        if name.startswith("Dummy"):  # a constant score has no curve; chance and prevalence lines stand in for it
            continue
        x, y = {"roc": (c["roc"]["fpr"], c["roc"]["tpr"]), "pr": (c["pr"]["recall"], c["pr"]["precision"]),
                "cal": (c["calibration"]["mean_predicted"], c["calibration"]["observed"])}[kind]
        ui.model_line(fig, name, x, y, name == SEL)
    if kind == "pr":
        fig.add_hline(y=prev, line=dict(dash="dot", color=ui.MUTED), annotation_text=f"prevalence {prev:.3f}",
                      annotation_position="bottom left")
    else:
        fig.add_scatter(x=[0, 1], y=[0, 1], name="chance" if kind == "roc" else "perfect calibration", showlegend=False,
                        mode="lines", line=dict(dash="dot", color="#A0A8B0", width=1.5))  # named in the caption
    titles = {"roc": ("False positive rate", "True positive rate"), "pr": ("Recall (default)", "Precision (default)"),
              "cal": ("Mean predicted probability", "Observed default rate")}[kind]
    fig.update_layout(xaxis=dict(title=titles[0], range=[0, 1]), yaxis=dict(title=titles[1], range=[0, 1]))
    return fig


a, b = st.columns(2, gap="large")
with a:
    ui.chart(curves("roc"), height=420)
    ui.caption("Figure 3.1", f"ROC curves, {PART[part]}; dotted diagonal = chance. Fixed 0–1 axes shared by every curve figure.",
               "results/evaluation_summary.json")
with b:
    ui.chart(curves("pr"), height=420)
    ui.caption("Figure 3.2", f"Precision–recall for the default class, {PART[part]}; dotted line = prevalence "
               "(the dummy baseline).", "results/evaluation_summary.json")
a, b = st.columns(2, gap="large")
with a:
    ui.chart(curves("cal"), height=420)
    ui.caption("Figure 3.3", f"Calibration, {PART[part]}: 10 equal-width bins; points on the dotted diagonal are well "
               "calibrated.", "results/evaluation_summary.json")
with b:
    cal = ev["calibration"]
    ui.html_table(["Policy validation", "Brier", "ECE"], [
        [f"{cal['selected_model']}, uncalibrated (shipped)", f"{cal['uncalibrated_val_brier']:.4f}", f"{cal['uncalibrated_val_ece']:.4f}"],
        ["Platt-scaled (assessed only)", f"{cal['platt_val_brier']:.4f}", f"{cal['platt_val_ece']:.4f}"]], num_cols=(1, 2))
    ui.caption("Table 3.4", "Calibration assessment. The gain from Platt scaling is negligible, so no calibration "
               "layer was shipped and explanations describe exactly the displayed probability.",
               "results/evaluation_summary.json")

ui.section("3.5", "Confusion matrices")
rows = ev[part]
names = [r["model"] for r in rows if not r["model"].startswith("Dummy")]
m = st.selectbox("Model", names, index=names.index(SEL))
r = next(x for x in rows if x["model"] == m)


def confusion(cm, title):
    z = [[cm["tn"], cm["fp"]], [cm["fn"], cm["tp"]]]
    text = [[f"{v:,}<br>{v / sum(row):.1%} of row" for v in row] for row in z]
    fig = go.Figure(go.Heatmap(z=z, x=["Predicted: no default", "Predicted: default"],
                               y=["Actual: no default", "Actual: default"], text=text, texttemplate="%{text}",
                               colorscale=[[0, "#F4F6F5"], [1, ui.TEAL]], showscale=False, xgap=2, ygap=2))
    fig.update_layout(title=dict(text=title, font=dict(size=14)), yaxis_autorange="reversed")
    return fig


a, b = st.columns(2, gap="large")
with a:
    ui.chart(confusion(r["at_0.5_confusion"], "At 0.5"), height=300)
with b:
    ui.chart(confusion(r["at_selected_confusion"], f"At frozen threshold {r['at_selected_threshold']:.3f}"), height=300)
s = ev["recall70_scenario"]
ui.caption("Figure 3.4", f"{m}, {PART[part]}. Moving the threshold changes the classifications, never the "
           f"probabilities. Academic scenario: the threshold for ≥ 70% validation recall ({s['threshold']:.3f}) gives "
           f"final-test recall {s['final_test']['recall']:.3f} and precision {s['final_test']['precision']:.3f}.",
           "results/evaluation_summary.json")

ui.section("3.6", "Descriptive subgroup audit")
sg = pd.DataFrame(ev["subgroup_audit_final_test"])
table(pd.DataFrame({"Model": sg.group + ": " + sg.value, "Clients": sg.n, "Defaults": sg.defaults,
                    "Prevalence": sg.prevalence, "Mean predicted": sg.mean_predicted, "Flag rate": sg.flag_rate,
                    "TPR": sg.tpr, "FPR": sg.fpr, "Precision": sg.precision, "Brier": sg.brier})
      .rename(columns={"Model": "Group"}))
ui.caption("Table 3.5", f"{SEL} on the final test at the frozen threshold. Rates are blank for groups with fewer "
           "than 30 defaults or non-defaults. SEX is not a model input; excluding it does not establish fairness.",
           "results/evaluation_summary.json")
ui.awaiting("Bootstrap intervals for subgroup differences.", "Not yet computed; read these rates as descriptive only.")

c = st.columns(3)
for col, f in zip(c, ["dev_cv_results.csv", "policy_val_results.csv", "final_test_results.csv"]):
    col.download_button(f"Download {f}", (C.RESULTS_DIR / f).read_bytes(), f, "text/csv", use_container_width=True)
