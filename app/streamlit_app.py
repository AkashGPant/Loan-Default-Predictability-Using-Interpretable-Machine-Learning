"""Streamlit dashboard entry point. Loads frozen artifacts only; never retrains.

Run from the project root:  streamlit run app/streamlit_app.py
Pages live in app/views/; shared helpers in app/ui.py.
"""
import sys
from pathlib import Path

import streamlit as st

APP = Path(__file__).resolve().parent
sys.path[:0] = [str(APP.parent), str(APP)]  # project root (src) and app dir (ui, views)

import ui  # noqa: E402
from src import config as C  # noqa: E402

st.set_page_config(page_title="Credit Default XAI", page_icon=":material/menu_book:", layout="wide")
ui.apply_style()
ui.need(C.BUNDLE_PATH, "python -m src.train")
meta = ui.get_bundle()["meta"]

pages = {
    "Study": [st.Page("views/methodology.py", title="§1 Dataset & Methodology", url_path="methodology", default=True)],
    "Model": [st.Page("views/analyze.py", title="§2 Analyze Client", url_path="analyze-client")],
    "Evidence": [st.Page("views/performance.py", title="§3 Model Performance", url_path="model-performance"),
                 st.Page("views/explainability.py", title="§4 Explainability Lab", url_path="explainability-lab")],
}
nav = st.navigation(pages)
with st.sidebar:
    st.markdown("**Credit Default XAI**  \nWorking paper · " + meta["model_version"])
    st.caption(f"{meta['selected_model']} · threshold {meta['threshold']:.1%}  \n"
               "Historical credit-card default study (UCI 350, Taiwan 2005). Not for lending decisions.")
nav.run()
