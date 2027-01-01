import pandas as pd
import streamlit as st

from utils import charts, data as D, ui

# Conclusions always use the complete project data, so filters or uploads cannot change them
full = D.load_clean()
M, P = (full[full.subject == s] for s in D.SUBJECTS)
gaps = D.gap_table(full).set_index(["comparison", "subject"])


def both(fn):
    return fn(M), fn(P)


def gap(name, s):
    r = gaps.loc[(name, s)]
    return f"{r.gap:+.2f} ({r.low:.2f} to {r.high:.2f})"


ui.header("Findings & recommendations",
          "What the evidence supports, how strong it is, and what it cannot tell you. Paired numbers are Math first, then Portuguese. This page always uses all 1,044 project records and ignores the filters.", data=full)

fail0, fail1 = both(lambda d: d[d.failures == 0].lower_grade.mean()), both(lambda d: d[d.failures > 0].lower_grade.mean())
study3, study1 = both(lambda d: d[d.studytime == 3].G3.mean()), both(lambda d: d[d.studytime == 1].G3.mean())
r23 = both(lambda d: d.G2.corr(d.G3))
rho = both(lambda d: D.spearman_with_g3(d)["Absences"])
zero = both(lambda d: int(d.zero_final.sum()))
nozero = both(lambda d: d[d.G3 > 0].G3.mean())
FINDINGS = [
    ("Past failures mark the widest gap", f"{gaps.loc[('No past failure vs any', 'Math')].gap:.1f} and {gaps.loc[('No past failure vs any', 'Portuguese')].gap:.1f} points",
     f"Share finishing at 0-9 with no past failure and with one or more: Math {fail0[0]:.0%} and {fail1[0]:.0%}, Portuguese {fail0[1]:.0%} and {fail1[1]:.0%}.",
     "Groups with 2 or 3 failures have only 14 to 17 records."),
    ("Earlier grades track the final grade closely", f"r = {r23[0]:.2f} and {r23[1]:.2f}",
     f"G2 and G3 move together in both subjects. On average Math goes {M.grade_change.mean():+.2f} from G1 to G3 and Portuguese {P.grade_change.mean():+.2f}.",
     "These are grades from the same year, so this shows progression and not a cause."),
    ("Final grades of 0 are a separate pattern", f"{zero[0]} and {zero[1]} records",
     f"{int(M.zero_after_nonzero_G2.sum())} Math and {int(P.zero_after_nonzero_G2.sum())} Portuguese records had a G2 above 0. {int((full[full.G3 == 0].absences == 0).sum())} of the {int(full.zero_final.sum())} also show 0 absences. Without zeros the mean moves from {M.G3.mean():.2f} to {nozero[0]:.2f} in Math and from {P.G3.mean():.2f} to {nozero[1]:.2f} in Portuguese.",
     "The reason is not recorded. It may be a missed exam or a dropout."),
    ("More study time goes with higher grades, up to a point", f"{study3[0] - study1[0]:+.1f} and {study3[1] - study1[1]:+.1f} points",
     f"5-10h compared with under 2h: Math {study3[0]:.2f} and {study1[0]:.2f}, Portuguese {study3[1]:.2f} and {study1[1]:.2f}. More than 10h is not higher.",
     "Hours are self-reported. The effect is small in Math and medium in Portuguese."),
    ("Absences are a weak signal", f"ρ = {rho[0]:+.2f} and {rho[1]:+.2f}",
     "The rank correlation with G3 is close to zero in Math and slightly negative in Portuguese.",
     "A few records with very many absences pull the averages up."),
    ("Support gaps are not evidence about support", gap("School support vs none", "Math").split(" ")[0] + " points in Math",
     f"School support: Math {gap('School support vs none', 'Math')}, Portuguese {gap('School support vs none', 'Portuguese')}. Paid classes point up in Math and down in Portuguese.",
     "Support often goes to students who already struggle."),
    ("Parent education goes with a modest gap", f"{gaps.loc[('Parent education 3-4 vs 0-2', 'Math')].gap:+.1f} and {gaps.loc[('Parent education 3-4 vs 0-2', 'Portuguese')].gap:+.1f} points",
     f"Secondary or higher compared with less: Math {gap('Parent education 3-4 vs 0-2', 'Math')}, Portuguese {gap('Parent education 3-4 vs 0-2', 'Portuguese')}.",
     "Context only. Do not target students by family background."),
    ("School, sex and age gaps are mixed", "Opposite signs",
     f"Girls compared with boys: Math {gap('Girls vs boys', 'Math')}, Portuguese {gap('Girls vs boys', 'Portuguese')}.",
     "Mousinho da Silveira has 46 Math records, and age 19+ has 29."),
]
ui.html('<div class="fgrid">' + "".join(
    f'<div class="finding"><div class="big">{big}</div><h4>{t}</h4><p>{ev}</p><div class="cav">{ui.icon("warning")}<span>Caution: {cav}</span></div></div>'
    for t, big, ev, cav in FINDINGS) + "</div>")
st.write("")

ui.panel("evidence", "The evidence side by side",
         "Gap in mean G3 with a 95% bootstrap interval. Hollow markers include 0 or have a group under 30.",
         charts.forest(gaps.reset_index()))

st.subheader("Recommendations for discussion", anchor=False)
RECOMMENDATIONS = [
    ["1", "Review records after G1 and again after G2, not only at the final grade", "Strong", "Low"],
    ["2", "Use past failures as a reason to start a conversation, never as a label", "Strong", "Medium"],
    ["3", "Find out why some final grades are 0 before drawing any conclusion", "Solid count", "Medium"],
    ["4", "Offer help with study routines and planning, not only more hours", "Moderate", "Low"],
    ["5", "Follow up on absences as a second signal, next to grades and failures", "Weak", "Low"],
    ["6", "Record when and why support is given, so that it can be evaluated properly later", "Data gap", "Low"],
]
ui.html('<div class="recs">' + "".join(
    f'<div class="rec"><div class="num">{n}</div><div class="what">{what}</div>'
    f'<div class="tags"><span>Evidence: {evidence.lower()}</span><span>Risk of misuse: {risk.lower()}</span></div></div>'
    for n, what, evidence, risk in RECOMMENDATIONS) + "</div>")

a, b = st.columns(2, gap="medium")
with a, st.container(border=True, key="panel_limits"):
    ui.html('<div class="p-title">Limitations</div>')
    st.markdown("""- **Association is not causation.** These are observations, not an experiment.
- **Records are not people.** About 382 students are in both files, and there is no student ID.
- **Two schools, 2005-2006.** Results may not hold for other places or years.
- **Self-reported answers** such as study time and alcohol use can be wrong.
- **Coded scales.** A 4 in study time is not twice a 2, so averages of codes are only rough guides.
- **Many comparisons.** When many factors are checked, some gaps appear by chance.
- **No dates.** G1 to G3 is progress within one year, not a long-term trend.""")
with b, st.container(border=True, key="panel_ethics"):
    ui.html('<div class="p-title">Using this responsibly</div>')
    st.markdown("""- Do not say that a student will fail. Nothing here predicts an individual.
- Do not select students by sex, school, age, family or lifestyle.
- Show the number of records with every average.
- Report groups, not individuals. Combined attributes can identify someone.
- Check the pattern without final grades of 0 before acting on it.""")

with st.expander("Where each assignment question is answered"):
    st.dataframe(pd.DataFrame([
        ["1", "Distributions of G1, G2 and G3", "Home; Academic performance"],
        ["2", "Average final grade in the two subjects", "Academic performance"],
        ["3", "Study time and final grade", "Study habits & attendance"],
        ["4", "Past failures and outcomes", "Study habits & attendance"],
        ["5", "Absences across grade bands", "Study habits & attendance, Absences tab"],
        ["6", "Family education and grades", "Student & family context, Parents tab"],
        ["7", "School and extra support", "Student & family context, Support tab"],
        ["8", "Activities and free time", "Study habits & attendance, Activities tab"],
        ["9", "School, sex and age group", "Student & family context, School tab"],
        ["10", "Common combinations in the lower range", "Lower-grade profiles"],
        ["11", "Change between periods", "Home; Academic performance"],
        ["12", "Support-oriented recommendations", "This page"],
    ], columns=["Q", "Question", "Where"]), hide_index=True, width="stretch")
