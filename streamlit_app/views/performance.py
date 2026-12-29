import pandas as pd
import streamlit as st

from utils import charts, data as D, ui

df, full = ui.current()
ui.header("Academic performance", "How grades are spread, how the two subjects differ, and how much changes during the year.")
ui.guard(df)
ui.subject_key(df)
ui.kpi_row(df, full)

# ---- distribution
period = st.segmented_control("Grade period", list(charts.PERIODS), default="G3", required=True,
                              format_func=charts.PERIODS.get)
dist = (df.groupby(["subject", period]).size().rename("Records").reset_index()
        .rename(columns={"subject": "Subject", period: "Grade"}))
ui.panel("dist", "Grade distribution", "Q1 and Q2. What does a typical grade look like in each subject?",
         charts.grade_bars(df, period),
         insight=ui.per_subject(df, lambda s, d:
             f"<b>{s}:</b> mean {d[period].mean():.2f}, median {d[period].median():g}, {ui.pct((d[period] == 0).mean())} "
             f"graded 0.") + " The subjects have different courses and exams, so a gap between them is not a gap in ability.",
         table=dist)

# ---- bands, with click to drill down
tab = pd.crosstab(df["subject"], df["grade_band"]).reindex(columns=D.BANDS, fill_value=0).reset_index()
event = ui.panel("bands", "Final grades by band", "Click a segment to see who is in that band.",
                 charts.band_bars(df), table=tab.rename(columns={"subject": "Subject"}), on_select="points")
points = event.selection.points if event else []
if points:
    subject, band = points[0]["customdata"][:2]
    everyone = df[df.subject == subject]
    chosen = everyone[everyone.grade_band == band]
    with st.container(border=True, key="panel_drill"):
        st.markdown(f"**{subject}, {band}** compared with all {subject} records in view")
        if len(chosen) < D.HIDE_N:
            st.info(f"Fewer than {D.HIDE_N} records, so details are hidden.")
        else:
            cells = st.columns(5)
            for cell, (label, fn, fmt) in zip(cells, [
                ("Records", len, "{:,.0f}"),
                ("Average absences", lambda d: d.absences.mean(), "{:.1f}"),
                ("Any past failure", lambda d: (d.failures > 0).mean() * 100, "{:.0f}%"),
                ("Study under 2h", lambda d: (d.studytime == 1).mean() * 100, "{:.0f}%"),
                ("Average G1", lambda d: d.G1.mean(), "{:.1f}")]):
                cell.metric(label, fmt.format(fn(chosen)))
                cell.caption(f"all: {fmt.format(fn(everyone))}")

# ---- progression
st.subheader("Progress from G1 to G3", anchor=False)
subjects = ui.subjects_in(df)
flow = subjects[0] if len(subjects) == 1 else st.segmented_control("Show the flow for", subjects, default=subjects[0], required=True)
part = df[df.subject == flow]
g1_low, g3_low = part.G1 <= 9, part.G3 <= 9
ui.panel("flow", f"Movement between grade bands, {flow}",
         "Q11. The same band limits are applied to G1, G2 and G3. Red flows drop into the lower-grade band.",
         charts.band_flow(df, flow),
         insight=f"Of the {g1_low.sum()} records that started in the 0-9 range, <b>{(g1_low & g3_low).sum()}</b> also finished there "
                 f"and <b>{(g1_low & ~g3_low).sum()}</b> finished at 10 or above. "
                 f"{(~g1_low & g3_low).sum()} records started at 10 or above and finished in the 0-9 range.")
a, b = st.columns(2, gap="medium")
with a:
    ui.panel("means", "Mean grade in each period", "Bars show the 95% interval of the mean.", charts.period_means(df),
             insight=ui.per_subject(df, lambda s, d: f"{s}: <b>{d.grade_change.mean():+.2f}</b> points from G1 to G3."))
with b:
    ui.panel("change", "Points gained or lost", "Final grade minus first-period grade, per record.", charts.change_bars(df),
             insight=ui.per_subject(df, lambda s, d:
                 f"{s}: {ui.pct((d.grade_change > 0).mean())} improved, {ui.pct((d.grade_change < 0).mean())} dropped."))
