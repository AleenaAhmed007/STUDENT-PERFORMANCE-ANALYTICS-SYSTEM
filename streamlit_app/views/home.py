import streamlit as st

from utils import charts, ui

df, full = ui.current()

ui.header("Three grades, one school year",
          "Each dot below is one student record in one subject. Press play to watch the records move from the first period "
          "to the final grade, then use the pages on the left to explore what goes along with those grades.")
ui.guard(df)

ui.panel("journey", "How do grades move through the year?",
         "Portuguese records stack above the line and Math records below. Hover a dot to see its three grades.",
         charts.grade_journey(df),
         insight="<b>Watch the left edge.</b> " + ui.per_subject(df, lambda s, d:
             f"In {s}, records graded 0 go from {(d.G1 == 0).sum()} in the first period to {(d.G3 == 0).sum()} in the last.")
             + " The dataset does not say why. It could be a missed exam or a dropout, so the sidebar lets you exclude them.")

st.subheader("At a glance", anchor=False)
ui.kpi_row(df, full)

left, right = st.columns([3, 2], gap="medium")
with left, st.container(border=True, key="panel_nav"):
    st.markdown("**Where to go next**")
    for path, label, text in [
        ("views/performance.py", "Academic performance", "Grade distributions, bands, and movement between periods"),
        ("views/habits.py", "Study habits & attendance", "Study time, past failures, absences, activities and free time"),
        ("views/family.py", "Student & family context", "Parent education and jobs, support, school, sex and age"),
        ("views/lower_grades.py", "Lower-grade profiles", "Which indicators occur together, and a support screen for discussion"),
        ("views/explorer.py", "Compare anything", "Choose two groups and test how large the gap really is"),
        ("views/findings.py", "Findings & recommendations", "What the evidence supports, and what it does not"),
        ("views/data_quality.py", "Data, quality & download", "Preview, checks, definitions, CSV download and upload"),
    ]:
        a, b = st.columns([2, 3], vertical_alignment="center")
        a.page_link(path, label=label)
        b.caption(text)
with right, st.container(border=True, key="panel_about"):
    st.markdown("**About the project**")
    st.markdown(
        "A school coordination office wants to know which factors go along with grades, and where extra support may be "
        "worth discussing.\n\n"
        "- **Data:** two public secondary schools in Portugal, 2005-2006\n"
        "- **Files:** Mathematics (395 records) and Portuguese (649 records)\n"
        "- **Grades:** 0 to 20, given in three periods: G1, G2 and G3 (final)\n"
        "- **One row** is one student in one subject. About 382 students are in both files, so records are not unique "
        "people and the subjects are never added together.")
    st.caption("Data Visualization, 5th semester, Group 3")
