import pandas as pd
import streamlit as st

from utils import charts, data as D, ui

df, full = ui.current()
ui.header("Lower-grade profiles",
          "Which indicators tend to occur together among records with a final grade of 0 to 9, and a screening rule for discussion.")
ui.guard(df)

INDICATORS = {
    "Past failure": lambda d: d["failures"] >= 1,
    "Studies under 2h": lambda d: d["studytime"] == 1,
    "Goes out often (4-5)": lambda d: d["goout"] >= 4,
    "10+ absences": lambda d: d["absences"] >= 10,
    "School support": lambda d: d["schoolsup"] == "yes",
    "No plan for higher education": lambda d: d["higher"] == "no",
    "No internet at home": lambda d: d["internet"] == "no",
}
subjects = ui.subjects_in(df)
subject = subjects[0] if len(subjects) == 1 else st.segmented_control("Subject for this page", subjects, default=subjects[0], required=True)
part = df[df.subject == subject]
low, other = part[part.lower_grade], part[~part.lower_grade]

profiles, screen_tab = st.tabs(["Common combinations", "Support screen"])

with profiles:
    if min(len(low), len(other)) < D.HIDE_N:
        st.info("There are too few records in one of the two grade groups to compare. Widen the filters.")
    else:
        single = pd.DataFrame([{"Indicator": k, "low": f(low).mean(), "other": f(other).mean()} for k, f in INDICATORS.items()])
        single["gap"] = single.low - single.other
        top = single.sort_values("gap").iloc[-1]
        chosen = st.multiselect("Indicators to combine", list(INDICATORS), max_selections=5,
                                default=["Past failure", "Studies under 2h", "Goes out often (4-5)", "School support"],
                                help="These four are the same indicators as SQL query Q12.")
        if len(chosen) < 2:
            st.info("Choose at least two indicators.")
        else:
            flags = pd.DataFrame({k: INDICATORS[k](part) for k in chosen})
            flags["lower"] = part["lower_grade"]
            combos = flags.groupby(chosen)["lower"].agg(n_all="size", n_low="sum").reset_index()
            combos["share_low"] = combos.n_low / len(low) * 100
            combos["share_other"] = (combos.n_all - combos.n_low) / len(other) * 100
            combos["rate"] = combos.n_low / combos.n_all * 100
            shown = combos[combos.n_all >= D.HIDE_N].sort_values("n_low", ascending=False).head(10).reset_index(drop=True)
            ui.panel("upset", f"Most common combinations, {subject}",
                     "Q10. Each column is one combination; dark dots show which indicators apply. Compare red with grey.",
                     charts.upset(shown, chosen),
                     insight=f"Taken one at a time, <b>{top.Indicator.lower()}</b> differs most between the groups: "
                             f"{ui.pct(top.low)} of lower-grade records and {ui.pct(top.other)} of the others. "
                             f"{int((~flags.loc[flags.lower, chosen].any(axis=1)).sum())} of the {len(low)} lower-grade records have none of the chosen indicators.",
                     table=shown.rename(columns={"n_all": "Records", "n_low": "In lower range", "share_low": "% of lower-grade",
                                                 "share_other": "% of others", "rate": "% of combination in lower range"}).round(1))
        route = st.multiselect("Fields to follow", list(D.FACTORS), default=["parent_edu_max", "studytime", "failures"],
                               max_selections=4, format_func=lambda c: D.FACTORS[c][0])
        if route:
            ui.panel("paths", f"Follow the records, {subject}",
                     "Red ribbons are records with a final grade of 0-9. Drag a column to reorder it.",
                     charts.paths(part, route))

with screen_tab:
    st.warning("**A screening indicator for discussion. It is not a diagnosis or a prediction.** The thresholds are examples and "
               "need the instructor's or school's approval before any use.", icon=":material/front_hand:")
    basis = st.radio("Grade used by the rule", ["G3", "G2"], horizontal=True,
                     format_func={"G3": "Final grade (project definition)", "G2": "Second-period grade (known before the final)"}.get)
    c1, c2, c3 = st.columns(3)
    max_grade = c1.slider("Grade is at or below", 5, 12, 9)
    percentile = c2.slider("Absences at or above this percentile", 50, 95, 75, step=5)
    min_fail = c3.slider("Or past failures at least", 1, 3, 1)
    cutoff = full.loc[full.subject == subject, "absences"].quantile(percentile / 100)
    flagged = D.screen(part, basis, max_grade, min_failures=min_fail, cutoff=cutoff)
    a, b, c = st.columns(3)
    a.metric("Records on the list", f"{flagged.sum()} of {len(part)}", border=True)
    b.metric("Share of records", ui.pct(flagged.mean()), border=True)
    c.metric(f"Absence cut-off, {subject}", f"{cutoff:g} or more", border=True)
    default = (basis, max_grade, percentile, min_fail) == ("G3", 9, 75, 1)
    st.caption(f"Rule: {basis} ≤ {max_grade} **and** (absences ≥ {cutoff:g} **or** past failures ≥ {min_fail}). "
               + ("These are the project defaults used in the notebook and the SQL database." if default else
                  "You changed the project defaults, so this count will not match the notebook or the SQL database."))
    if basis == "G2" and flagged.sum() >= D.HIDE_N:
        hit = part[flagged].lower_grade.mean()
        missed = (part.lower_grade & ~flagged).sum()
        st.markdown(f"Looking back, {ui.pct(hit)} of the records on this list finished in the 0-9 range, and {missed} records that "
                    "finished there were not on it. This describes past records only.")
    st.markdown("**Does the list fall more heavily on some groups?**")
    rows = []
    for col in ["sex", "school", "address", "age_group"]:
        for key, name in D.FACTORS[col][1].items():
            mask = part[col] == key
            if mask.sum() >= D.HIDE_N:
                rows.append({"Factor": D.FACTORS[col][0], "Group": name, "n": int(mask.sum()),
                             "On the list": int(flagged[mask].sum()), "Share": flagged[mask].mean() * 100,
                             "Note": "" if mask.sum() >= D.MIN_N else "n < 30, unstable"})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch", column_config={
        "Share": st.column_config.ProgressColumn("Share on the list", format="%.1f%%", min_value=0, max_value=100)})
    st.caption("An uneven share can reflect grade patterns or school context, not need. Ask why before using the list.")
