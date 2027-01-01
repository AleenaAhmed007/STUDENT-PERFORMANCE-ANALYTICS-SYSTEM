import streamlit as st

from utils import charts, ui

df, full = ui.current()

ui.header("Three grades, one school year",
          "Each dot below is one student record in one subject. Press play to watch the records move from the first period "
          "to the final grade, then explore what goes along with those grades.", big=True)
ui.guard(df)

ui.panel("journey", "How do grades move through the year?",
         "Portuguese records stack above the line and Math records below. Hover a dot to see its three grades.",
         charts.grade_journey(df),
         insight="<b>Watch the left edge.</b> " + ui.per_subject(df, lambda s, d:
             f"In {s}, records graded 0 go from {(d.G1 == 0).sum()} in the first period to {(d.G3 == 0).sum()} in the last.")
             + " The dataset does not say why. It could be a missed exam or a dropout, so the sidebar lets you exclude them.")

st.subheader("At a glance", anchor=False)
ui.kpi_row(df, full)

st.subheader("Where to go next", anchor=False)
LINKS = [
    ("views/performance.py", "bar_chart", "Academic performance", "Grade distributions, bands, and movement between periods"),
    ("views/habits.py", "schedule", "Study habits & attendance", "Study time, past failures, absences, activities and free time"),
    ("views/family.py", "family_restroom", "Student & family context", "Parent education and jobs, support, school, sex and age"),
    ("views/lower_grades.py", "search_insights", "Lower-grade profiles", "Which indicators occur together, and a support screen for discussion"),
    ("views/explorer.py", "compare_arrows", "Compare anything", "Choose two groups and test how large the gap really is"),
    ("views/findings.py", "lightbulb", "Findings & recommendations", "What the evidence supports, and what it does not"),
]
for start in range(0, len(LINKS), 3):
    for col, (path, symbol, label, text) in zip(st.columns(3), LINKS[start:start + 3]):
        with col, st.container(key=f"nav_{symbol}", height="stretch"):
            ui.html(f'<span class="nav-ico">{ui.icon(symbol)}</span>')
            st.page_link(path, label=label)
            ui.html(f'<div class="nav-txt">{text}</div>')

st.write("")
with st.container(border=True, key="panel_about"):
    ui.html('<div class="p-title">About the project</div>')
    st.markdown(
        "A school coordination office wants to know which factors go along with grades, and where extra support may be "
        "worth discussing.\n\n"
        "- **Data:** two public secondary schools in Portugal, 2005-2006\n"
        "- **Files:** Mathematics (395 records) and Portuguese (649 records)\n"
        "- **Grades:** 0 to 20, given in three periods: G1, G2 and G3 (final)\n"
        "- **One row** is one student in one subject. About 382 students are in both files, so records are not unique "
        "people and the subjects are never added together.")
    st.caption("Data Visualization, 5th semester, Group 3")
    st.page_link("views/data_quality.py", label="Preview, check or download the data", icon=":material/database:")
