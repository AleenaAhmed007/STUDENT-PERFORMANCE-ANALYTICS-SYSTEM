"""Student Performance Analytics - Group 3, Data Visualization.

Run:  streamlit run app.py
"""
from pathlib import Path

import streamlit as st

from utils import data as D
from utils import ui

st.set_page_config(page_title="Student Performance Analytics", page_icon=":material/school:",
                   layout="wide", initial_sidebar_state="auto")
ui.html(ui.CSS)
ASSETS = Path(__file__).parent / "assets"
st.logo(str(ASSETS / "logo.svg"), size="large", icon_image=str(ASSETS / "icon.svg"))   # icon only when the sidebar is closed

PAGES = {
    "": [st.Page("views/home.py", title="Home", icon=":material/home:", default=True)],
    "Analysis": [
        st.Page("views/performance.py", title="Academic performance", icon=":material/bar_chart:"),
        st.Page("views/habits.py", title="Study habits & attendance", icon=":material/schedule:"),
        st.Page("views/family.py", title="Student & family context", icon=":material/family_restroom:"),
        st.Page("views/lower_grades.py", title="Lower-grade profiles", icon=":material/search_insights:"),
    ],
    "Explore": [st.Page("views/explorer.py", title="Compare anything", icon=":material/compare_arrows:")],
    "Conclusions": [
        st.Page("views/findings.py", title="Findings & recommendations", icon=":material/lightbulb:"),
        st.Page("views/data_quality.py", title="Data, quality & download", icon=":material/database:"),
    ],
}
page = st.navigation(PAGES)

try:
    full = D.load_clean()
except FileNotFoundError as error:
    st.error(f"The cleaned data was not found: `{error.filename}`. Keep the `data/` folder next to `streamlit_app/`, "
             "as in the project repository, then reload.")
    st.stop()

# An uploaded file that passed validation replaces the project records for this session only
if "uploaded" in st.session_state:
    full = st.session_state["uploaded"]
    st.info("You are viewing an uploaded file, not the project data. Switch back on the **Data, quality & download** page.",
            icon=":material/upload_file:")

st.session_state["_full"] = full
st.session_state["_df"] = ui.sidebar_filters(full)
page.run()

st.divider()
st.caption("Source: [UCI Student Performance, dataset 320](https://archive.ics.uci.edu/dataset/320/student+performance), "
           "Cortez & Silva (2008). Results describe associations in records from two Portuguese schools, 2005-2006. "
           "They are not causes and not predictions about any student.")
