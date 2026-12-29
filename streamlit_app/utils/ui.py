"""Page furniture: styling, KPI cards, chart panels and the shared sidebar filters."""
import pandas as pd
import streamlit as st

from utils import data as D
from utils.theme import SUBJECT_COLOR

CSS = """
<style>
.block-container {max-width: 1240px; padding-top: 2.6rem; padding-bottom: 4rem;}
h1 {font-weight: 750 !important; letter-spacing: -0.025em; padding-bottom: .2rem !important;}
h2 {font-weight: 700 !important; letter-spacing: -0.015em; font-size: 1.5rem !important;}
[class*="st-key-panel_"] {background: #fff; border-radius: 14px; box-shadow: 0 1px 2px rgba(22,33,58,.05);}
.lede {color: #55617a; font-size: 1.06rem; max-width: 85ch; margin: 0 0 .6rem; line-height: 1.55;}
.p-title {font-weight: 680; font-size: 1.08rem; color: #16213a; line-height: 1.3;}
.p-sub {color: #66718a; font-size: .88rem; margin-top: 2px; line-height: 1.45;}
.insight {background: #f3f5fa; border-radius: 9px; padding: .6rem .85rem; font-size: .92rem;
          color: #2a3550; line-height: 1.5; margin-bottom: 1rem;}
[data-testid="stMetric"] {background: #fff;}
[data-testid="stMetricValue"] {font-weight: 700; font-size: 1.7rem; letter-spacing: -.02em;}
.kpis {display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin: .3rem 0 1.4rem;}
@media (max-width: 760px) {.kpis {grid-template-columns: repeat(2, 1fr);} .kpi {padding: 10px 11px;} .kpi .val {font-size: 1.15rem;}}
.kpi {background: #fff; border: 1px solid #dbe1ec; border-radius: 14px; padding: 14px 16px 12px;
      box-shadow: 0 1px 2px rgba(22,33,58,.05);}
.kpi .lab {font-size: .82rem; color: #66718a; margin-bottom: 8px;}
.kpi .row {display: flex; align-items: baseline; gap: 8px; padding: 2px 0;}
.kpi .dot {width: 9px; height: 9px; border-radius: 50%; flex: none; align-self: center;}
.kpi .sub {font-size: .8rem; color: #66718a; flex: 1;}
.kpi .val {font-size: 1.45rem; font-weight: 720; color: #16213a; letter-spacing: -.02em;}
.kpi .solo {font-size: 1.95rem;}
.kpi .delta {font-size: .76rem; color: #66718a; margin-top: 2px;}
.keys {display: flex; flex-wrap: wrap; gap: 6px 18px; font-size: .85rem; color: #55617a; margin: .1rem 0 .5rem;}
.keys span {display: inline-flex; align-items: center; gap: 7px;}
.keys i {width: 11px; height: 11px; border-radius: 50%; display: inline-block; box-sizing: border-box;}
.finding {background:#fff; border:1px solid #dbe1ec; border-radius:14px; padding:16px 18px; height:100%;}
.finding .big {font-size:1.35rem; font-weight:740; letter-spacing:-.02em; color:#16213a;}
.finding h4 {margin:0 0 6px; padding:0; font-size:1.02rem; color:#16213a;}
.finding p {margin:4px 0; font-size:.92rem; color:#3b4660; line-height:1.5;}
.finding .cav {color:#66718a; font-size:.85rem;}
.fgrid {display:grid; grid-template-columns:repeat(auto-fit,minmax(225px,1fr)); gap:14px;}
</style>
"""


def html(markup):
    st.markdown(markup, unsafe_allow_html=True)


def header(title, lede):
    st.title(title, anchor=False)
    html(f'<p class="lede">{lede}</p>')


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
    ("n_records", "Student records", "{:,.0f}"),
    ("avg_final_grade", "Average final grade (0-20)", "{:.2f}"),
    ("median_final_grade", "Median final grade", "{:.1f}"),
    ("fail_band_share", "Lower-grade share (G3 ≤ 9)", "{:.1%}"),
    ("avg_absences", "Average absences", "{:.2f}"),
    ("avg_grade_change", "Average change, G1 to G3", "{:+.2f}"),
]


def kpi_row(df, baseline=None):
    """Six KPI cards. Each subject keeps its own value; they are never added together."""
    now = {s: D.kpis(df[df.subject == s]) for s in subjects_in(df)}
    base = {s: D.kpis(baseline[baseline.subject == s]) for s in now} if baseline is not None else None
    filtered = base is not None and any(now[s]["n_records"] != base[s]["n_records"] for s in now)
    cards = []
    for key, label, fmt in KPI_SPEC:
        rows = ""
        for s, values in now.items():
            solo = " solo" if len(now) == 1 else ""
            rows += (f'<div class="row"><span class="dot" style="background:{SUBJECT_COLOR[s]}"></span>'
                     f'<span class="sub">{s}</span><span class="val{solo}">{fmt.format(values[key])}</span></div>')
            if filtered:
                rows += f'<div class="delta">all {s} records: {fmt.format(base[s][key])}</div>'
        cards.append(f'<div class="kpi"><div class="lab">{label}</div>{rows}</div>')
    html(f'<div class="kpis">{"".join(cards)}</div>')


def panel(key, title, question, fig, insight=None, table=None, on_select=None):
    """One chart card: title, the question it answers, chart, insight and the data as a table."""
    with st.container(border=True, key=f"panel_{key}"):
        html(f'<div class="p-title">{title}</div><div class="p-sub">{question}</div>')
        kwargs = {"on_select": "rerun", "selection_mode": on_select} if on_select else {}
        event = st.plotly_chart(fig, key=f"chart_{key}", theme=None, width="stretch",
                                config={"displaylogo": False, "displayModeBar": bool(on_select),
                                        "modeBarButtonsToRemove": ["zoomIn2d", "zoomOut2d", "autoScale2d"]},
                                **kwargs)
        if insight:
            html(f'<div class="insight">{insight}</div>')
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
