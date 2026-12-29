import streamlit as st

from utils import charts, data as D, ui

df, full = ui.current()
ui.header("Compare anything", "Choose your own factor, or define two groups and see whether the gap is large, small or just noise.")
ui.guard(df)
ui.subject_key(df, small=True)
label = lambda c: D.FACTORS[c][0]

one, two, all_ = st.tabs(["One factor", "Two groups", "All factors ranked"])

with one:
    c1, c2, c3 = st.columns([2, 2, 1.4])
    factor = c1.selectbox("Factor", list(D.FACTORS), format_func=label, index=list(D.FACTORS).index("goout"))
    outcome = c2.selectbox("Outcome", list(D.OUTCOMES), format_func=D.OUTCOMES.get)
    view = c3.segmented_control("Chart", ["Means", "Shapes"], default="Means", required=True)
    fig = charts.group_dots(df, factor, outcome, 430) if view == "Means" else charts.violins(df, factor, outcome)
    ui.panel("one", f"{D.OUTCOMES[outcome]} by {label(factor).lower()}",
             f"Groups with fewer than {D.HIDE_N} records are hidden.", fig,
             table=ui.nice(D.group_stats(df, factor, outcome), label(factor)))

with two:
    subjects = ui.subjects_in(df)
    subject = subjects[0] if len(subjects) == 1 else st.segmented_control("Subject", subjects, default=subjects[0], required=True, key="two_subject")
    part = df[df.subject == subject]
    cols, groups = st.columns(2, gap="medium"), []
    presets = [("failures", [0]), ("failures", [1, 2, 3])]
    for col, name, (field0, values0) in zip(cols, "AB", presets):
        with col, st.container(border=True, key=f"panel_group{name}"):
            st.markdown(f"**Group {name}**")
            field = st.selectbox("Field", list(D.FACTORS), format_func=label, index=list(D.FACTORS).index(field0), key=f"field{name}")
            names = D.FACTORS[field][1]
            values = st.multiselect("Values", list(names), default=values0 if field == field0 else [], format_func=names.get, key=f"vals{name}_{field}")
            group = part[part[field].isin(values)]
            st.caption(f"{len(group)} records")
            groups.append(group)
    a, b = groups
    overlap = len(a.index.intersection(b.index))
    if min(len(a), len(b)) < D.HIDE_N:
        st.info(f"Choose values so that both groups have at least {D.HIDE_N} records.")
    elif overlap:
        st.warning(f"{overlap} records are in both groups. Change the values so the groups do not overlap.")
    else:
        gap, lo, hi = D.mean_gap(a.G3, b.G3)
        d = D.cohens_d(a.G3, b.G3)
        m = st.columns(4)
        m[0].metric("Mean G3, group A", f"{a.G3.mean():.2f}", border=True)
        m[1].metric("Mean G3, group B", f"{b.G3.mean():.2f}", border=True)
        m[2].metric("Gap (A minus B)", f"{gap:+.2f} points", border=True)
        m[3].metric("Effect size (Cohen's d)", f"{d:.2f}, {D.size_word(d)}", border=True)
        clear = lo > 0 or hi < 0
        text = (f"The 95% interval for the gap is <b>{lo:.2f} to {hi:.2f}</b>. " +
                ("It does not include 0, so the gap is unlikely to be only noise. " if clear else
                 "It includes 0, so these records cannot rule out that there is no gap. "))
        a0, b0 = a[a.G3 > 0], b[b.G3 > 0]
        if min(len(a0), len(b0)) >= D.HIDE_N:
            g0, l0, h0 = D.mean_gap(a0.G3, b0.G3)
            text += f"Without final grades of 0 the gap is {g0:+.2f} ({l0:.2f} to {h0:.2f}). "
        if min(len(a), len(b)) < D.MIN_N:
            text += f"One group has fewer than {D.MIN_N} records, so treat this as unstable. "
        ui.html(f'<div class="insight">{text}Even a clear gap is an association. It does not show that one thing causes the other.</div>')

with all_:
    gaps = D.gap_table(df)
    if gaps.empty:
        st.info("Too few records to compare groups. Widen the filters.")
    else:
        ui.panel("forest", "Which gaps in final grade are largest?",
                 "Gap in mean G3 (first group minus second) with a 95% bootstrap interval. Hollow: interval includes 0, or a group is under 30.",
                 charts.forest(gaps),
                 insight="A filled marker far from zero is the strongest evidence here. Turn on <b>Exclude final grades of 0</b> in the "
                         "sidebar to see which gaps shrink or change direction.",
                 table=gaps.rename(columns={"low": "95% low", "high": "95% high", "d": "Cohen's d", "small": "group under 30"}).round(2))
    if all((df.subject == s).sum() >= D.MIN_N for s in ui.subjects_in(df)):
        ui.panel("corr", "Rank correlation with the final grade",
                 "Q22. Spearman correlation suits 1-5 answers because it uses order only. G1 and G2 are left out: they are earlier grades, not factors.",
                 charts.correlation_dots(df),
                 insight="Most factors sit close to zero. No single background or lifestyle answer explains much of the grade on its own.")
        with st.expander("Full correlation matrix"):
            for tab, s in zip(st.tabs(ui.subjects_in(df)), ui.subjects_in(df)):
                tab.plotly_chart(charts.corr_matrix(df, s), theme=None, width="stretch", key=f"matrix_{s}", config={"displayModeBar": False})
