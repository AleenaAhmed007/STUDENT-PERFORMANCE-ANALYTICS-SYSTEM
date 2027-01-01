"""Page furniture: styling, KPI cards, chart panels and the shared sidebar filters."""
import re

import pandas as pd
import streamlit as st

from utils import data as D
from utils.theme import SUBJECT_COLOR

CSS = """
<style>
.block-container {max-width: 1240px; padding-top: 3.6rem; padding-bottom: 4rem;}
h1, h2, h3 {letter-spacing: -0.02em;}
h2, h3 {font-weight: 700 !important;}
.ico {font-family: "Material Symbols Rounded"; font-weight: 400; font-style: normal; line-height: 1; letter-spacing: normal;
      text-transform: none; white-space: nowrap; font-feature-settings: "liga"; flex: none;}

/* page banner: squared exercise-book paper with the real grade counts drawn on it */
.banner {display: flex; align-items: center; justify-content: space-between; gap: 32px; border-radius: 20px; overflow: hidden;
         padding: 22px 32px; margin-bottom: 1.1rem; color: #fff; background-color: #232b63;
         background-image: linear-gradient(rgba(255,255,255,.045) 1px, transparent 1px),
                           linear-gradient(90deg, rgba(255,255,255,.045) 1px, transparent 1px);
         background-size: 22px 22px;}
.banner .words {flex: 1 1 auto; min-width: 0;}
.banner h1 {color: #fff; font-weight: 750; font-size: 2.3rem; line-height: 1.1; padding: 0; margin: 0 0 .55rem; text-wrap: balance;}
.banner p {color: #d3d9f2; font-size: 1.04rem; line-height: 1.5; margin: 0; max-width: 62ch;}
.banner figure {margin: 0; flex: 0 0 270px;}
.banner svg {display: block; width: 100%; height: auto;}
.banner figcaption {font-size: .78rem; color: #c3cbea; margin-top: 8px; display: flex; gap: 6px 14px; flex-wrap: wrap;}
.banner figcaption i {width: 9px; height: 9px; border-radius: 3px; display: inline-block; margin-right: 6px;}
.banner.big {padding: 44px 42px;}
.banner.big h1 {font-size: 3.3rem;}
.banner.big p {font-size: 1.12rem; max-width: 48ch;}
.banner.big figure {flex-basis: 430px;}
@media (max-width: 1000px) {.banner figure {display: none;} .banner, .banner.big {padding: 24px 22px;} .banner.big h1 {font-size: 2.3rem;}}

/* chart cards */
[class*="st-key-panel_"] {background: #fff; border-radius: 18px; box-shadow: 0 1px 2px rgba(22,33,58,.04), 0 8px 24px -14px rgba(22,33,58,.18);}
.p-title {font-family: "Bricolage Grotesque", sans-serif; font-weight: 700; font-size: 1.22rem; color: #16213a; line-height: 1.3;}
.p-sub {color: #5b667f; font-size: .92rem; margin-top: 4px; line-height: 1.5;}
.p-sub b {display: inline-block; background: #e8e7fd; color: #3a32b8; border-radius: 6px; padding: 0 7px; margin-right: 7px; font-size: .8rem; font-weight: 650;}
.insight {display: flex; gap: 11px; background: #fff5d1; border-radius: 12px; padding: .75rem .95rem; font-size: .95rem;
          color: #3d3516; line-height: 1.55; margin-bottom: 1rem;}
.insight .ico {font-size: 1.3rem; color: #8a6500; margin-top: 1px;}
[data-testid="stMetric"] {background: #fff;}
[data-testid="stMetricValue"] {font-weight: 700; font-size: 1.7rem; letter-spacing: -.02em;}
.js-plotly-plot .sankey text {text-shadow: none !important; fill: #16213a !important; fill-opacity: 1 !important;}

/* headline numbers */
.kpis {display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin: .3rem 0 1.4rem;}
.kpi {background: #fff; border: 1px solid #dbe1ec; border-radius: 18px; padding: 16px 18px;}
.kpi .lab {display: flex; align-items: center; gap: 10px; font-size: .92rem; font-weight: 600; color: #3b4660; margin-bottom: 14px;}
.kpi .lab .ico {font-size: 1.2rem; color: #232b63; background: #ffe08a; border-radius: 9px; padding: 6px;}
.kpi .row {display: flex; gap: 12px;}
.kpi .cell {flex: 1; min-width: 0;}
.kpi .val {font-family: "Bricolage Grotesque", sans-serif; font-size: 1.95rem; font-weight: 700; color: #16213a; letter-spacing: -.02em; line-height: 1.1;}
.kpi .sub {display: flex; align-items: center; gap: 6px; font-size: .84rem; color: #5b667f; margin-top: 5px;}
.kpi .dot {width: 9px; height: 9px; border-radius: 50%; flex: none;}
.kpi .delta {font-size: .8rem; color: #5b667f; margin-top: 3px;}
@media (max-width: 760px) {.kpis {grid-template-columns: 1fr;}}
.keys {display: flex; flex-wrap: wrap; gap: 6px 18px; font-size: .9rem; color: #4a556e; margin: .1rem 0 .5rem;}
.keys span {display: inline-flex; align-items: center; gap: 7px;}
.keys i {width: 11px; height: 11px; border-radius: 50%; display: inline-block; box-sizing: border-box;}

/* home page links: the link covers the whole card */
[class*="st-key-nav_"] {position: relative; background: #fff; border: 1px solid #dbe1ec; border-radius: 18px; padding: 18px 18px 32px; gap: .35rem;
                        height: 100%; transition: transform .16s ease-out, border-color .16s, box-shadow .16s;}
[class*="st-key-nav_"]:hover {transform: translateY(-3px); border-color: #4f46e5; box-shadow: 0 12px 26px -16px rgba(35,43,99,.5);}
[class*="st-key-nav_"]:focus-within {border-color: #4f46e5;}
[class*="st-key-nav_"] [data-testid="stElementContainer"], [class*="st-key-nav_"] [data-testid="stPageLink"],
[class*="st-key-nav_"] [data-testid="stPageLink"] * {position: static !important;}
[class*="st-key-nav_"] a {padding: 0; background: transparent !important;}
[class*="st-key-nav_"] a::after {content: ""; position: absolute; inset: 0; border-radius: 18px;}
[class*="st-key-nav_"] a p {font-weight: 680; font-size: 1.05rem; color: #16213a; white-space: normal;}
.nav-ico {display: inline-flex; font-size: 1.5rem; padding: 9px; border-radius: 12px; background: #e8e7fd; color: #3a32b8;}
.nav-txt {font-size: .92rem; color: #5b667f; line-height: 1.45;}
@media (prefers-reduced-motion: reduce) {[class*="st-key-nav_"] {transition: none;} [class*="st-key-nav_"]:hover {transform: none;}}

/* findings and recommendations */
.fgrid {display: grid; grid-template-columns: repeat(auto-fit, minmax(225px, 1fr)); gap: 16px;}
.finding {display: flex; flex-direction: column; background: #fff; border: 1px solid #dbe1ec; border-radius: 18px; padding: 18px;}
.finding .big {font-family: "Bricolage Grotesque", sans-serif; font-size: 1.4rem; line-height: 1.15; font-weight: 750; letter-spacing: -.02em; color: #4038c9;}
.finding h4 {margin: 8px 0 4px; padding: 0; font-size: 1.08rem; line-height: 1.3; color: #16213a;}
.finding p {margin: 4px 0 14px; font-size: .94rem; color: #3b4660; line-height: 1.5;}
.finding .cav {display: flex; gap: 8px; margin-top: auto; padding: 9px 11px; background: #fff5d1; border-radius: 10px; color: #4d431c; font-size: .87rem;}
.finding .cav .ico {font-size: 1.1rem; color: #8a6500;}
.recs {background: #fff; border: 1px solid #dbe1ec; border-radius: 18px; padding: 4px 22px; margin-bottom: .6rem;}
.rec {display: grid; grid-template-columns: 34px 1fr auto; gap: 16px; align-items: center; padding: 14px 0; border-top: 1px solid #e8ecf3;}
.rec:first-child {border-top: 0;}
.rec .num {font-family: "Bricolage Grotesque", sans-serif; font-weight: 700; width: 34px; height: 34px; border-radius: 10px; background: #ffe08a;
           color: #232b63; display: grid; place-items: center;}
.rec .what {font-size: 1rem; color: #16213a; line-height: 1.4;}
.rec .tags {display: flex; gap: 8px; flex-wrap: wrap;}
.rec .tags span {font-size: .82rem; background: #eef1f8; color: #3b4660; border-radius: 7px; padding: 3px 9px; white-space: nowrap;}
@media (max-width: 760px) {.rec {grid-template-columns: 34px 1fr;} .rec .tags {grid-column: 2;}}
</style>
"""


def html(markup):
    st.markdown(markup, unsafe_allow_html=True)


def icon(name):
    """A Material icon inside our own HTML. Streamlit already loads this font for the menu."""
    return f'<span class="ico" aria-hidden="true">{name}</span>'


# Lighter steps of the two subject colours, for the dark banner only
BANNER_COLOR = {"Math": "#a9a4ff", "Portuguese": "#4fd1bf"}


def banner_art(data, period="G3"):
    """The real number of records at each grade: Portuguese above the line, Math below."""
    counts = {s: data[data.subject == s][period].value_counts().reindex(range(21), fill_value=0) for s in subjects_in(data)}
    if not counts:
        return ""
    scale = 62 / max(1, max(c.max() for c in counts.values()))
    bars, bottom = "", 67 + max(2, counts["Math"].max() * scale) if "Math" in counts else 64
    for s, c in counts.items():
        for grade, n in c.items():
            if n:
                h = max(2, n * scale)
                y = 64 - h if s == "Portuguese" else 67
                bars += f'<rect x="{grade * 14 + 2}" y="{y:.1f}" width="10" height="{h:.1f}" rx="2.5" fill="{BANNER_COLOR[s]}"/>'
    names = "".join(f'<span><i style="background:{BANNER_COLOR[s]}"></i>{s}</span>' for s in reversed(list(counts)))
    return (f'<figure><svg viewBox="0 0 296 {bottom:.0f}" aria-hidden="true">{bars}</svg>'
            f'<figcaption><span>Final grades, 0 to 20</span>{names}</figcaption></figure>')


def header(title, lede, big=False, data=None):
    art = banner_art(st.session_state["_full"] if data is None else data)
    html(f'<div class="banner{" big" if big else ""}"><div class="words"><h1>{title}</h1><p>{lede}</p></div>{art}</div>')


def insight_box(text):
    html(f'<div class="insight">{icon("lightbulb")}<div>{text}</div></div>')


def subject_key(df, small=False):
    """Colour key shown once per page: the same colour means the same subject everywhere."""
    items = [f'<span><i style="background:{SUBJECT_COLOR[s]}"></i>{s} (n = {(df.subject == s).sum():,})</span>'
             for s in subjects_in(df)]
    if small:
        items.append(f'<span><i style="border:2px solid #66718a"></i>Hollow marker: fewer than {D.MIN_N} records, unstable</span>')
    html(f'<div class="keys">{"".join(items)}</div>')


def subjects_in(df):
    return [s for s in D.SUBJECTS if (df["subject"] == s).any()]


KPI_SPEC = [
    ("n_records", "groups", "Student records", "{:,.0f}"),
    ("avg_final_grade", "school", "Average final grade (0-20)", "{:.2f}"),
    ("median_final_grade", "align_horizontal_center", "Median final grade", "{:.1f}"),
    ("fail_band_share", "trending_down", "Lower-grade share (G3 ≤ 9)", "{:.1%}"),
    ("avg_absences", "event_busy", "Average absences", "{:.2f}"),
    ("avg_grade_change", "swap_vert", "Average change, G1 to G3", "{:+.2f}"),
]


def kpi_row(df, baseline=None):
    """Six KPI cards. Each subject keeps its own value; they are never added together."""
    now = {s: D.kpis(df[df.subject == s]) for s in subjects_in(df)}
    base = {s: D.kpis(baseline[baseline.subject == s]) for s in now} if baseline is not None else None
    filtered = base is not None and any(now[s]["n_records"] != base[s]["n_records"] for s in now)
    cards = []
    for key, symbol, label, fmt in KPI_SPEC:
        rows = ""
        for s, values in now.items():
            rows += (f'<div class="cell"><div class="val">{fmt.format(values[key])}</div>'
                     f'<div class="sub"><span class="dot" style="background:{SUBJECT_COLOR[s]}"></span>{s}</div>')
            if filtered:
                rows += f'<div class="delta">unfiltered: {fmt.format(base[s][key])}</div>'
            rows += "</div>"
        cards.append(f'<div class="kpi"><div class="lab">{icon(symbol)}{label}</div><div class="row">{rows}</div></div>')
    html(f'<div class="kpis">{"".join(cards)}</div>')


def panel(key, title, question, fig, insight=None, table=None, on_select=None):
    """One chart card: title, the question it answers, chart, insight and the data as a table."""
    question = re.sub(r"^(Q\d+(?: and Q\d+)?)\. ", r"<b>\1</b>", question)     # assignment question number as a tag
    with st.container(border=True, key=f"panel_{key}"):
        html(f'<div class="p-title">{title}</div><div class="p-sub">{question}</div>')
        kwargs = {"on_select": "rerun", "selection_mode": on_select} if on_select else {}
        event = st.plotly_chart(fig, key=f"chart_{key}", theme=None, width="stretch",
                                config={"displaylogo": False, "displayModeBar": bool(on_select),
                                        "modeBarButtonsToRemove": ["zoomIn2d", "zoomOut2d", "autoScale2d"]},
                                **kwargs)
        if insight:
            insight_box(insight)
        if table is not None:
            with st.expander("View the numbers"):
                st.dataframe(table, hide_index=True, width="stretch")
        return event


def nice(stats, label):
    """Readable version of a group_stats table."""
    out = stats[["subject", "group", "n", "mean", "ci", "median", "lower_share"]].copy()
    out["lower_share"] = (out["lower_share"] * 100).round(1)
    out["note"] = out["n"].lt(D.MIN_N).map({True: f"n < {D.MIN_N}, unstable", False: ""})
    out.columns = ["Subject", label, "n", "Mean", "± 95% interval", "Median", "Lower-grade share %", "Note"]
    return out.round(2)


# ---------------------------------------------------------------- filters
FILTER_DEFAULTS = {"f_subject": "Both", "f_school": [], "f_sex": [], "f_age": [], "f_study": [],
                   "f_fail": "All", "f_abs": (0, 75), "f_zero": False}


def reset_filters():
    for key, value in FILTER_DEFAULTS.items():
        st.session_state[key] = value


def sidebar_filters(full):
    """Shared filters. They keep their values while the user moves between pages."""
    for key, value in FILTER_DEFAULTS.items():
        st.session_state.setdefault(key, value)
    names = D.SCHOOL_NAMES
    with st.sidebar:
        st.markdown("**Filters**")
        st.segmented_control("Subject", ["Both", *D.SUBJECTS], key="f_subject", required=True,
                             help="Subjects are shown side by side and never added together.")
        st.pills("School", list(names), format_func=names.get, selection_mode="multi", key="f_school")
        st.pills("Sex", ["F", "M"], format_func={"F": "Female", "M": "Male"}.get, selection_mode="multi", key="f_sex")
        st.pills("Age group", D.AGE_GROUPS, selection_mode="multi", key="f_age")
        st.pills("Weekly study time", list(D.STUDY_LABELS), format_func=D.STUDY_LABELS.get,
                 selection_mode="multi", key="f_study")
        st.selectbox("Past failures", ["All", "None", "One or more"], key="f_fail")
        st.slider("Absences", 0, 75, key="f_abs")
        st.toggle("Exclude final grades of 0", key="f_zero",
                  help="A final grade of 0 may be a missed exam or a dropout. Use this to check whether a pattern still holds.")
    s = st.session_state
    df = full
    if s.f_subject != "Both":
        df = df[df.subject == s.f_subject]
    for key, col in [("f_school", "school"), ("f_sex", "sex"), ("f_age", "age_group"), ("f_study", "studytime")]:
        if s[key]:
            df = df[df[col].isin(s[key])]
    if s.f_fail != "All":
        df = df[(df.failures == 0) if s.f_fail == "None" else (df.failures >= 1)]
    low, high = s.f_abs
    # The slider ends at 75; an uploaded file may go higher, so the top position means "75 or more"
    df = df[(df.absences >= low) & ((df.absences <= high) | (high == 75))]
    if s.f_zero:
        df = df[df.G3 > 0]
    with st.sidebar:
        st.caption(f"**{len(df):,}** of {len(full):,} records match")
        st.button("Reset filters", on_click=reset_filters, width="stretch", icon=":material/restart_alt:")
    return df


def guard(df):
    """Stop when nothing is left; warn when what is left is too small to read."""
    if df.empty:
        st.warning("No records match these filters. Widen one of them, or use **Reset filters** in the sidebar.")
        st.stop()
    for s in subjects_in(df):
        n = int((df.subject == s).sum())
        if n < D.MIN_N:
            st.warning(f"Only {n} {s} record(s) match. Below {D.MIN_N} records the averages are unstable, so do not draw conclusions.")


def pct(x):
    return f"{x * 100:.1f}%"


def per_subject(df, fn):
    """Join one sentence per subject, so insights stay separate and follow the filters."""
    parts = [fn(s, df[df.subject == s]) for s in subjects_in(df)]
    return " ".join(p for p in parts if p)


def current():
    """The filtered and full tables prepared by app.py."""
    return st.session_state["_df"], st.session_state["_full"]
