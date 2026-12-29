import pandas as pd
import streamlit as st

from utils import charts, data as D, ui

df, full = ui.current()
ui.header("Student & family context",
          "Background and support. This is context for understanding the school, never a reason to target a student.")
ui.guard(df)
ui.subject_key(df, small=True)

family, support, groups = st.tabs(["Parents", "Support", "School, sex & age"])

with family:
    ui.panel("edu", "Mother's and father's education together", "Q6. Mean G3. Blank: under 5 records. Asterisk: under 30.",
             charts.heat(df, "Fedu", "Medu", height=410),
             insight=ui.per_subject(df, lambda s, d: "" if min((d.parent_edu_max >= 3).sum(), (d.parent_edu_max <= 2).sum()) < D.HIDE_N else
                 f"<b>{s}:</b> mean {d[d.parent_edu_max >= 3].G3.mean():.2f} when a parent has secondary or higher education, "
                 f"{d[d.parent_edu_max <= 2].G3.mean():.2f} otherwise.")
                 + " Within each of those groups, individual grades still range widely.",
             table=ui.nice(D.group_stats(df, "parent_edu_max"), "Highest parent education"))
    who = st.segmented_control("Parent's job", ["Mjob", "Fjob"], default="Mjob", required=True,
                               format_func={"Mjob": "Mother", "Fjob": "Father"}.get)
    ui.panel("jobs", f"{D.FACTORS[who][0]} and final grade", "Q24. Mean with 95% interval, over all records.",
             charts.group_dots(df, who), table=ui.nice(D.group_stats(df, who), "Job"))

with support:
    fields = ["schoolsup", "famsup", "paid", "internet", "higher"]
    ui.panel("support", "Support and home resources: yes compared with no",
             "Q7. Mean final grade for students who answered yes and no.", charts.dumbbell(df, fields),
             insight="<b>Read this carefully.</b> Lower grades among students with school support do not show that support fails. "
                     "Support is usually given to students who are already struggling.",
             table=ui.nice(pd.concat(
                 [D.group_stats(df, f).assign(group=lambda t, f=f: D.FACTORS[f][0] + ": " + t["group"]) for f in fields]), "Group"))

with groups:
    dim = st.segmented_control("Compare by", ["school", "sex", "age_group", "address"], default="school", required=True,
                               format_func=lambda c: D.FACTORS[c][0])
    a, b = st.columns([3, 2], gap="medium")
    with a:
        ui.panel("groups", f"Final grade by {D.FACTORS[dim][0].lower()}", "Q9. Check n under each group before comparing.",
                 charts.group_dots(df, dim), table=ui.nice(D.group_stats(df, dim), D.FACTORS[dim][0]))
    with b:
        ui.panel("groupshare", "Lower-grade share", "Share of each group with G3 ≤ 9.",
                 charts.lower_share_bars(df, dim, height=390))
    st.info("Group sizes are uneven. For example, Mousinho da Silveira has 46 Math records and Gabriel Pereira has 349. "
            "In the full data the gap between girls and boys points in opposite directions in the two subjects.",
            icon=":material/balance:")
