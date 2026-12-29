import streamlit as st

from utils import charts, data as D, ui

df, full = ui.current()
ui.header("Study habits & attendance",
          "Study time, past failures, absences and free time, each set against the final grade.")
ui.guard(df)
ui.subject_key(df, small=True)


def compare(d, mask_a, mask_b, text):
    """Fill `text` with two group means, or say nothing when a group is too small."""
    a, b = d.loc[mask_a, "G3"], d.loc[mask_b, "G3"]
    return "" if min(len(a), len(b)) < D.HIDE_N else text.format(a=a.mean(), b=b.mean(), gap=a.mean() - b.mean())


grades, attendance, leisure = st.tabs(["Study time & failures", "Absences", "Activities & free time"])

with grades:
    stats = D.group_stats(df, "studytime")
    ui.panel("study", "Study time and final grade", "Q3. Do records with more weekly study time have higher final grades?",
             charts.group_dots(df, "studytime"),
             insight=ui.per_subject(df, lambda s, d: compare(d, d.studytime == 3, d.studytime == 1,
                 f"<b>{s}:</b> studying 5-10h goes with a mean of {{a:.2f}}, under 2h with {{b:.2f}} ({{gap:+.2f}})."))
                 + " Hours are self-reported. In the full data, more than 10h is not higher than 5-10h.",
             table=ui.nice(stats, "Study time"))
    a, b = st.columns(2, gap="medium")
    with a:
        ui.panel("fail", "Past failures and lower grades", "Q4. How often does each group finish in the 0-9 range?",
                 charts.lower_share_bars(df, "failures"),
                 insight=ui.per_subject(df, lambda s, d: "" if (d.failures > 0).sum() < D.HIDE_N or (d.failures == 0).sum() < D.HIDE_N else
                     f"<b>{s}:</b> {ui.pct(d[d.failures == 0].lower_grade.mean())} with no past failure, "
                     f"{ui.pct(d[d.failures > 0].lower_grade.mean())} with one or more."),
                 table=ui.nice(D.group_stats(df, "failures"), "Past failures"))
    with b:
        ui.panel("studyfail", "Both together", "Mean G3. Blank: under 5 records. Asterisk: under 30.",
                 charts.heat(df, "failures", "studytime", height=350),
                 insight="Read across a row: does the grade fall with failures even when study time is the same? "
                         "Most cells with failures are small, so read the direction and not the exact value.")

with attendance:
    ui.panel("absbox", "Absences across grade bands", "Q5. Do lower bands have more absences?",
             charts.absence_boxes(df),
             insight=ui.per_subject(df, lambda s, d:
                 "" if d.lower_grade.sum() < D.HIDE_N or (~d.lower_grade).sum() < D.HIDE_N else
                 f"<b>{s}:</b> median {d[d.lower_grade].absences.median():g} absences in the 0-9 range and "
                 f"{d[~d.lower_grade].absences.median():g} above it.")
                 + " A few very high counts pull the means up, so compare the boxes.")
    zero = df[df.G3 == 0]
    extra = (f" Of the {len(zero)} records with a final grade of 0, <b>{(zero.absences == 0).sum()}</b> also have 0 absences. "
             "That suggests those zeros are a special case and not ordinary low marks." if len(zero) else "")
    a, b = st.columns([3, 2], gap="medium")
    with a:
        ui.panel("absscatter", "Every record: absences and final grade", "Points are nudged slightly so they do not overlap.",
                 charts.absence_scatter(df), insight="There is no simple straight-line pattern." + extra)
    with b:
        ui.panel("absgroup", "Lower-grade share by absences", "Share of each absence group with G3 ≤ 9.",
                 charts.lower_share_bars(df, "absence_group", height=400),
                 table=ui.nice(D.group_stats(df, "absence_group"), "Absences"))

with leisure:
    pick = st.segmented_control("Show", ["freetime", "goout", "activities", "Dalc", "Walc"], default="freetime", required=True,
                                format_func=lambda c: D.FACTORS[c][0])
    ui.panel("leisure", f"{D.FACTORS[pick][0]} inside each grade band",
             "Q8. Each row adds up to 100%. Similar rows mean the factor does not separate the bands.",
             charts.share_heat(df, pick),
             insight=ui.per_subject(df, lambda s, d: "" if d[pick].dtype.kind not in "iuf" or d.lower_grade.sum() < D.HIDE_N
                 or (~d.lower_grade).sum() < D.HIDE_N else
                 f"<b>{s}:</b> average answer {d[d.lower_grade][pick].mean():.2f} in the 0-9 range, "
                 f"{d[~d.lower_grade][pick].mean():.2f} above it (scale 1 to 5).")
                 + " Treat lifestyle answers as context. They are self-reported and sensitive.")
    ui.panel("leisuredots", f"{D.FACTORS[pick][0]} and final grade", "Mean final grade with a 95% interval, over all records.",
             charts.group_dots(df, pick), table=ui.nice(D.group_stats(df, pick), D.FACTORS[pick][0]))
