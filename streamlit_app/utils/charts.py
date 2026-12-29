"""All Plotly figures. Every function takes a filtered table and returns one figure."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from utils import data as D
from utils.theme import (ALERT, BAND_COLOR, BLUES, DIVERGE, GRID, INK, MUTED, SUBJECT_COLOR, rgba, style)

PERIODS = {"G1": "First period (G1)", "G2": "Second period (G2)", "G3": "Final grade (G3)"}


def _subjects(df):
    return [s for s in D.SUBJECTS if (df["subject"] == s).any()]


def _facets(df, **kwargs):
    """One panel per subject, side by side."""
    subs = _subjects(df)
    titles = [f"{s} (n = {(df.subject == s).sum():,})" for s in subs]
    fig = make_subplots(rows=1, cols=len(subs), subplot_titles=titles, horizontal_spacing=0.09, **kwargs)
    return fig, subs


def _left_titles(fig):
    fig.update_annotations(font=dict(size=13, color=INK))


# ---------------------------------------------------------------- grades
def grade_journey(df):
    """Every record is one dot. Portuguese stacks upwards, Math downwards; Play moves G1 -> G2 -> G3."""
    per_row = 6
    subs = _subjects(df)

    def positions(part, period, sign):
        order = part.sort_values([period, "G3"]).index
        rank = part.loc[order].groupby(period).cumcount().reindex(part.index)
        x = part[period] + (rank % per_row - (per_row - 1) / 2) * 0.135
        return x, sign * (rank // per_row + 1.2)

    # One fixed vertical range for all three periods, so the axis never jumps
    top = {s: 2 + max(df[df.subject == s][p].value_counts().max() for p in PERIODS) // per_row for s in subs}
    up, down = top.get("Portuguese", 0) + 1.5, top.get("Math", 0) + 1.5

    def traces(period):
        out = []
        for s in subs:
            part = df[df.subject == s]
            x, y = positions(part, period, 1 if s == "Portuguese" else -1)
            out.append(go.Scatter(
                x=x, y=y, mode="markers", name=s, ids=part["record_id"],
                marker=dict(size=6.5, color=SUBJECT_COLOR[s], opacity=0.9, line=dict(width=0.6, color="#fff")),
                customdata=np.stack([part.G1, part.G2, part.G3], axis=-1),
                hovertemplate=s + " record<br>G1 %{customdata[0]}, G2 %{customdata[1]}, G3 %{customdata[2]}<extra></extra>"))
        return out

    def notes(period):
        # Anchored to the axes: labels anchored to the page are not refreshed during the animation
        out = [dict(x=-0.5, y=up, yshift=20, text=f"<b>{PERIODS[period]}</b>",
                    showarrow=False, font=dict(size=16, color=INK), xanchor="left")]
        for s in subs:
            part = df[df.subject == s]
            y = up * 0.86 if s == "Portuguese" else -down * 0.78
            out.append(dict(x=20.6, y=y, xanchor="right", showarrow=False, align="right",
                            text=f"<b>{s}</b><br>mean {part[period].mean():.2f}<br>"
                                 f"grades of 0: {(part[period] == 0).sum()}",
                            font=dict(size=13, color=INK)))
        out.append(dict(x=4.5, y=up * 0.93 if up > 1.5 else -down * 0.95, showarrow=False,
                        text="Lower-grade range (0-9)", font=dict(size=12, color="#b4363a")))
        return out

    fig = go.Figure(data=traces("G1"),
                    frames=[go.Frame(data=traces(p), name=p, layout=dict(annotations=notes(p))) for p in PERIODS])
    fig.add_vrect(x0=-0.6, x1=9.5, fillcolor=ALERT, opacity=0.055, line_width=0, layer="below")
    move = dict(frame=dict(duration=1500, redraw=False), transition=dict(duration=1100, easing="cubic-in-out"),
                mode="immediate")
    style(fig, height=520, annotations=notes("G1"), margin=dict(l=8, r=8, t=44, b=8),
          updatemenus=[dict(type="buttons", x=1, xanchor="right", y=1.12, yanchor="top", showactive=False,
                            bgcolor="#4f46e5", bordercolor="#4f46e5", font=dict(color="#fff", size=13),
                            pad=dict(l=6, r=6, t=2, b=2),
                            buttons=[dict(label="▶ Play G1 to G3", method="animate",
                                          args=[list(PERIODS), {**move, "fromcurrent": False}])])],
          sliders=[dict(active=0, x=0.03, len=0.94, y=-0.04, pad=dict(t=26, b=4), tickcolor="#cbd3e1",
                        bgcolor="#e8ecf3", bordercolor="#e8ecf3", activebgcolor="#4f46e5",
                        currentvalue=dict(visible=False), font=dict(color=MUTED),
                        steps=[dict(label=p, method="animate",
                                    args=[[p], {**move, "frame": dict(duration=900, redraw=False)}])
                               for p in PERIODS])])
    fig.update_xaxes(range=[-0.6, 20.7], tickmode="linear", dtick=1, fixedrange=True, showline=False)
    fig.update_yaxes(visible=False, range=[-down, up], fixedrange=True)
    return fig


def grade_bars(df, period):
    fig, subs = _facets(df, shared_yaxes=True)
    for i, s in enumerate(subs, 1):
        part = df[df.subject == s]
        share = part[period].value_counts(normalize=True).reindex(range(21), fill_value=0) * 100
        count = part[period].value_counts().reindex(range(21), fill_value=0)
        fig.add_bar(x=share.index, y=share, row=1, col=i, name=s, customdata=count,
                    marker=dict(color=[SUBJECT_COLOR[s] if g > 9 else rgba(SUBJECT_COLOR[s], 0.45) for g in range(21)],
                                cornerradius=3),
                    hovertemplate="Grade %{x}<br>%{y:.1f}% (%{customdata} records)<extra>" + s + "</extra>")
        med = part[period].median()
        fig.add_vline(x=med, line=dict(color=INK, width=1.5), row=1, col=i)
        fig.add_annotation(x=med, y=1, yref="y domain" if i == 1 else f"y{i} domain", text=f" median {med:g}",
                           showarrow=False, xanchor="left", row=1, col=i, font=dict(size=12))
    style(fig, height=340, bargap=0.14)
    fig.update_xaxes(dtick=2, title_text="Grade (paler bars are 0-9)")
    fig.update_yaxes(title_text="Share of records (%)", col=1)
    _left_titles(fig)
    return fig


def band_bars(df):
    """100% stacked bar per subject. customdata lets the page react to a click."""
    fig = go.Figure()
    subs = _subjects(df)
    tab = pd.crosstab(df["subject"], df["grade_band"]).reindex(index=subs, columns=D.BANDS, fill_value=0)
    share = tab.div(tab.sum(axis=1), axis=0) * 100
    for band in D.BANDS:
        dark = band in ("Fail (0-9)", "Good (14-15)", "Excellent (16-20)")
        fig.add_bar(y=subs, x=share[band], orientation="h", name=band,
                    marker=dict(color=BAND_COLOR[band], line=dict(color="#fff", width=2)),
                    customdata=[[s, band, int(tab.loc[s, band])] for s in subs],
                    text=[f"{v:.0f}%" if v >= 5 else "" for v in share[band]], textposition="inside",
                    insidetextanchor="middle", textangle=0,
                    textfont=dict(color="#fff" if dark else INK, size=13),
                    hovertemplate="%{customdata[0]}, " + band + "<br>%{x:.1f}% (%{customdata[2]} records)<extra></extra>")
    style(fig, height=130 + 78 * len(subs), legend=True, barmode="stack", bargap=0.35)
    fig.update_layout(legend_traceorder="normal", clickmode="event+select")
    fig.update_xaxes(visible=False, range=[0, 100], fixedrange=True)
    fig.update_yaxes(autorange="reversed", showgrid=False, tickfont=dict(size=14, color=INK), fixedrange=True)
    return fig


def band_flow(df, subject):
    """Sankey: how records move between grade bands from G1 to G2 to G3."""
    part = df[df.subject == subject]
    bands = pd.DataFrame({p: D.grade_band(part[p]) for p in PERIODS})
    top_down = D.BANDS[::-1]
    nodes = [(p, b) for p in PERIODS for b in top_down if (bands[p] == b).any()]
    index = {n: i for i, n in enumerate(nodes)}
    src, dst, val, col, tip = [], [], [], [], []
    for a, b in [("G1", "G2"), ("G2", "G3")]:
        for (x, y), n in bands.groupby([a, b]).size().items():
            src.append(index[(a, x)]); dst.append(index[(b, y)]); val.append(int(n))
            falls = D.BANDS.index(y) < D.BANDS.index(x)
            col.append(rgba(ALERT, 0.38) if y == D.BANDS[0] and falls else rgba("#7d93b3", 0.24))
            tip.append(f"{a} {x} to {b} {y}")
    fig = go.Figure(go.Sankey(
        arrangement="snap",
        node=dict(label=[b.split(" (")[0] for _, b in nodes], color=[BAND_COLOR[b] for _, b in nodes],
                  pad=14, thickness=14, line=dict(width=0),
                  customdata=[f"{p} {b}" for p, b in nodes],
                  hovertemplate="%{customdata}<br>%{value:.0f} records<extra></extra>"),
        link=dict(source=src, target=dst, value=val, color=col, customdata=tip,
                  hovertemplate="%{customdata}<br>%{value:.0f} records<extra></extra>")))
    style(fig, height=420, margin=dict(l=8, r=8, t=34, b=14))
    for x, p, anchor in [(0, "G1", "left"), (0.5, "G2", "center"), (1, "G3", "right")]:
        fig.add_annotation(x=x, y=1.09, xref="paper", yref="paper", text=PERIODS[p], showarrow=False,
                           xanchor=anchor, font=dict(size=12.5, color=MUTED))
    return fig


def period_means(df):
    fig = go.Figure()
    for s in _subjects(df):
        part = df[df.subject == s]
        m = [part[p].mean() for p in PERIODS]
        ci = [1.96 * part[p].std() / np.sqrt(len(part)) for p in PERIODS]
        fig.add_scatter(x=list(PERIODS), y=m, mode="lines+markers+text", name=s,
                        line=dict(color=SUBJECT_COLOR[s], width=2.5), marker=dict(size=10),
                        error_y=dict(array=ci, thickness=1.2, width=0, color=rgba(SUBJECT_COLOR[s], 0.5)),
                        text=[f"{v:.2f}  " for v in m], textposition="top left", textfont=dict(color=INK),
                        hovertemplate="%{x}: mean %{y:.2f} ± %{error_y.array:.2f}<extra>" + s + "</extra>")
    style(fig, height=340, legend=True)
    fig.update_xaxes(range=[-0.35, 2.25])
    fig.update_yaxes(title_text="Mean grade")
    return fig


def change_bars(df):
    fig, subs = _facets(df, shared_yaxes=True)
    for i, s in enumerate(subs, 1):
        part = df[df.subject == s]
        c = part["grade_change"].clip(-6, 6).value_counts().reindex(range(-6, 7), fill_value=0)
        colors = ["#c9363b" if k < 0 else "#aeb7c8" if k == 0 else "#2c51a3" for k in c.index]
        labels = ["-6 or less"] + [f"{k:+d}" if k else "0" for k in range(-5, 6)] + ["+6 or more"]
        fig.add_bar(x=list(c.index), y=c / len(part) * 100, marker=dict(color=colors, cornerradius=3), row=1, col=i,
                    customdata=np.stack([c.values, labels], axis=-1),
                    hovertemplate="Change %{customdata[1]}<br>%{y:.1f}% (%{customdata[0]} records)<extra>" + s + "</extra>")
    style(fig, height=340, bargap=0.14)
    fig.update_xaxes(tickvals=[-6, -4, -2, 0, 2, 4, 6], ticktext=["≤-6", "-4", "-2", "0", "+2", "+4", "≥+6"],
                     title_text="Points gained or lost, G1 to G3")
    fig.update_yaxes(title_text="Share of records (%)", col=1)
    _left_titles(fig)
    return fig


# ---------------------------------------------------------------- groups
def group_dots(df, col, value="G3", height=390):
    """Every record as a faint dot, the group mean with a 95% interval on top. Hollow = n < 30."""
    stats = D.group_stats(df, col, value)
    names = [g for g in D.FACTORS[col][1].values() if g in set(stats["group"])]
    pos = {g: i for i, g in enumerate(names)}
    subs = _subjects(df)
    shift = {s: (0 if len(subs) == 1 else (-0.2, 0.2)[i]) for i, s in enumerate(subs)}
    rng = np.random.default_rng(D.SEED)       # sideways jitter only; grades are not altered
    fig = go.Figure()
    for s in subs:
        part = df[df.subject == s]
        x = part[col].map(D.FACTORS[col][1]).map(pos)
        shown = part[col].isin(stats.loc[stats.subject == s, col])
        fig.add_scatter(x=(x + shift[s] + rng.uniform(-0.13, 0.13, len(part)))[shown], y=part[value][shown],
                        mode="markers", marker=dict(size=5, color=rgba(SUBJECT_COLOR[s], 0.2)),
                        hoverinfo="skip", showlegend=False)
    for s in subs:
        g = stats[stats.subject == s]
        small = g["n"] < D.MIN_N
        fig.add_scatter(x=g["group"].map(pos) + shift[s], y=g["mean"], mode="markers", name=s,
                        error_y=dict(array=g["ci"], thickness=2, width=0, color=SUBJECT_COLOR[s]),
                        marker=dict(size=13, color=np.where(small, "#fff", SUBJECT_COLOR[s]),
                                    line=dict(width=2.2, color=SUBJECT_COLOR[s])),
                        customdata=np.stack([g["group"], g["n"], g["ci"], g["median"], g["lower_share"] * 100], axis=-1),
                        hovertemplate="<b>%{customdata[0]}</b> (n = %{customdata[1]})<br>mean %{y:.2f} ± %{customdata[2]:.2f}"
                                      "<br>median %{customdata[3]}<br>lower-grade share %{customdata[4]:.1f}%<extra>" + s + "</extra>")
    ticks = []
    for g in names:
        ns = [str(int(stats[(stats.subject == s) & (stats.group == g)]["n"].sum())) for s in subs]
        ticks.append(f"{g}<br><span style='font-size:11px'>n = {' | '.join(ns)}</span>")
    style(fig, height=height)
    fig.update_xaxes(tickvals=list(range(len(names))), ticktext=ticks, range=[-0.55, len(names) - 0.45])
    fig.update_yaxes(title_text=D.OUTCOMES[value])
    return fig


def lower_share_bars(df, col, height=350):
    stats = D.group_stats(df, col)
    names = [g for g in D.FACTORS[col][1].values() if g in set(stats["group"])]
    fig = go.Figure()
    for s in _subjects(df):
        g = stats[stats.subject == s]
        small = g["n"] < D.MIN_N
        fig.add_bar(x=g["group"], y=g["lower_share"] * 100, name=s,
                    marker=dict(color=np.where(small, "#fff", SUBJECT_COLOR[s]), cornerradius=4,
                                line=dict(color=SUBJECT_COLOR[s], width=np.where(small, 2, 0))),
                    text=[f"{v * 100:.0f}%" for v in g["lower_share"]], textposition="outside", cliponaxis=False,
                    customdata=g["n"], hovertemplate="%{x}: %{y:.1f}% of %{customdata} records<extra>" + s + "</extra>")
    style(fig, height=height, bargroupgap=0.08)
    fig.update_xaxes(categoryorder="array", categoryarray=names, type="category", title_text=D.FACTORS[col][0])
    top = float(stats["lower_share"].max() * 100) if len(stats) else 100
    fig.update_yaxes(title_text="Share with G3 ≤ 9 (%)", range=[0, max(10, top * 1.15)])
    return fig


def heat(df, x, y, height=380):
    """Mean G3 for two factors together. Cells under 5 records stay blank, under 30 get an asterisk."""
    fig, subs = _facets(df, shared_yaxes=True)
    xn, yn = D.FACTORS[x][1], D.FACTORS[y][1]
    # Same colour scale for both subjects, so colours can be compared
    for i, s in enumerate(subs, 1):
        g = df[df.subject == s].groupby([y, x])["G3"].agg(["mean", "size"])
        mean = g["mean"].where(g["size"] >= D.HIDE_N).unstack().reindex(index=list(yn), columns=list(xn))
        n = g["size"].unstack().reindex(index=list(yn), columns=list(xn)).fillna(0)
        text = [[("" if pd.isna(m) else f"{m:.1f}" + ("*" if k < D.MIN_N else "")) for m, k in zip(r1, r2)]
                for r1, r2 in zip(mean.values, n.values)]
        fig.add_heatmap(z=mean, x=list(xn.values()), y=list(yn.values()), text=text, texttemplate="%{text}",
                        customdata=n, coloraxis="coloraxis", xgap=3, ygap=3, row=1, col=i, hoverongaps=False,
                        hovertemplate=f"{D.FACTORS[x][0]}: %{{x}}<br>{D.FACTORS[y][0]}: %{{y}}"
                                      "<br>mean G3 %{z:.2f} (n = %{customdata})<extra>" + s + "</extra>")
    style(fig, height=height, coloraxis=dict(colorscale=BLUES, cmin=6, cmax=15,
                                             colorbar=dict(title="Mean G3", thickness=10, len=0.8, outlinewidth=0)))
    fig.update_xaxes(title_text=D.FACTORS[x][0], type="category", ticks="", tickangle=0, tickfont_size=12)
    fig.update_yaxes(showgrid=False, type="category", ticks="")
    fig.update_yaxes(title_text=D.FACTORS[y][0], col=1)
    _left_titles(fig)
    return fig


def absence_boxes(df):
    fig = go.Figure()
    for s in _subjects(df):
        part = df[df.subject == s]
        fig.add_box(x=part["grade_band"], y=part["absences"], name=s, marker=dict(color=SUBJECT_COLOR[s], size=4,
                    opacity=0.55), line=dict(width=1.6), fillcolor=rgba(SUBJECT_COLOR[s], 0.18), boxmean=True)
    n = {b: [int(((df.subject == s) & (df.grade_band == b)).sum()) for s in _subjects(df)] for b in D.BANDS}
    style(fig, height=400, boxmode="group", boxgap=0.35)
    fig.update_xaxes(categoryorder="array", categoryarray=D.BANDS, tickvals=D.BANDS,
                     ticktext=[f"{b}<br><span style='font-size:11px'>n = {' | '.join(map(str, n[b]))}</span>" for b in D.BANDS])
    fig.update_yaxes(title_text="Absences (dashed line = mean)")
    return fig


def absence_scatter(df):
    """Zoomed scatter: absences against final grade."""
    rng = np.random.default_rng(D.SEED)
    fig = go.Figure()
    for s in _subjects(df):
        part = df[df.subject == s]
        fig.add_scatter(x=part["absences"] + rng.uniform(-.25, .25, len(part)), y=part["G3"] + rng.uniform(-.25, .25, len(part)),
                        mode="markers", name=s, customdata=np.stack([part.absences, part.G3], axis=-1),
                        marker=dict(size=8, color=rgba(SUBJECT_COLOR[s], 0.5), line=dict(color="#fff", width=0.7)),
                        hovertemplate="%{customdata[0]} absences, G3 = %{customdata[1]}<extra>" + s + "</extra>")
    fig.add_hline(y=9.5, line=dict(color=ALERT, width=1.2))
    fig.add_annotation(x=1, xref="x domain", y=9.5, text="lower-grade range below this line", showarrow=False,
                       yanchor="top", xanchor="right", font=dict(size=12))
    style(fig, height=400)
    fig.update_annotations(font_color="#b4363a")
    fig.update_xaxes(title_text="Absences")
    fig.update_yaxes(title_text="Final grade (G3)", range=[-1, 21])
    return fig


def dumbbell(df, fields):
    """No vs yes for each support field: two dots joined by a line."""
    fig, subs = _facets(df, shared_yaxes=True)
    labels = [D.FACTORS[f][0] for f in fields]
    for i, s in enumerate(subs, 1):
        stats = pd.concat([D.group_stats(df[df.subject == s], f).assign(label=D.FACTORS[f][0]) for f in fields])
        for lab in labels:
            g = stats[stats.label == lab]
            fig.add_scatter(x=g["mean"], y=[lab] * len(g), mode="lines", hoverinfo="skip", row=1, col=i,
                            line=dict(color="#c5cede", width=4), showlegend=False)
        for answer, color in [("No", "#8c99b0"), ("Yes", SUBJECT_COLOR[s])]:
            g = stats[stats.group == answer]
            fig.add_scatter(x=g["mean"], y=g["label"], mode="markers+text", row=1, col=i, name=answer,
                            text=[answer] * len(g), textposition="top center", textfont=dict(size=11.5, color=MUTED),
                            marker=dict(size=14, color=np.where(g["n"] < D.MIN_N, "#fff", color),
                                        line=dict(color=color, width=2)),
                            customdata=np.stack([g["n"], g["ci"], g["lower_share"] * 100], axis=-1),
                            hovertemplate="%{y}: " + answer + "<br>mean G3 %{x:.2f} ± %{customdata[1]:.2f}"
                                          "<br>n = %{customdata[0]}, lower-grade share %{customdata[2]:.1f}%<extra>" + s + "</extra>")
    style(fig, height=110 + 62 * len(fields))
    fig.update_xaxes(title_text="Mean final grade (G3)", showgrid=True, gridcolor=GRID, matches="x")
    fig.update_yaxes(showgrid=False, autorange="reversed", tickfont_color=INK)
    _left_titles(fig)
    return fig


def share_heat(df, col):
    """Row-percent table: how a factor is spread inside each grade band."""
    fig, subs = _facets(df, shared_yaxes=True)
    names = D.FACTORS[col][1]
    for i, s in enumerate(subs, 1):
        part = df[df.subject == s]
        n = pd.crosstab(part["grade_band"], part[col]).reindex(index=D.BANDS[::-1], columns=list(names), fill_value=0)
        share = n.div(n.sum(axis=1).replace(0, np.nan), axis=0) * 100
        fig.add_heatmap(z=share, x=list(names.values()), y=list(n.index), coloraxis="coloraxis", xgap=3, ygap=3,
                        texttemplate="%{z:.0f}%", customdata=n, row=1, col=i, hoverongaps=False,
                        hovertemplate="%{y}<br>" + D.FACTORS[col][0] + ": %{x}<br>%{z:.1f}% of the band "
                                      "(%{customdata} records)<extra>" + s + "</extra>")
    style(fig, height=350, coloraxis=dict(colorscale=BLUES, cmin=0, showscale=False))
    fig.update_xaxes(title_text=D.FACTORS[col][0], type="category", ticks="")
    fig.update_yaxes(showgrid=False, type="category", ticks="")
    _left_titles(fig)
    return fig


# ---------------------------------------------------------------- evidence
def forest(gaps):
    """Gap in mean G3 with its 95% bootstrap interval. Hollow = interval includes 0 or small group."""
    subs = [s for s in D.SUBJECTS if (gaps["subject"] == s).any()]
    fig = make_subplots(rows=1, cols=len(subs), shared_yaxes=True, subplot_titles=subs, horizontal_spacing=0.05)
    order = [k for k in D.GAP_TESTS if k in set(gaps["comparison"])][::-1]
    for i, s in enumerate(subs, 1):
        g = gaps[gaps.subject == s].set_index("comparison").reindex(order).dropna(subset=["gap"]).reset_index()
        weak = ((g["low"] <= 0) & (g["high"] >= 0)) | g["small"].astype(bool)
        fig.add_vline(x=0, line=dict(color="#9aa6bb", width=1.2), row=1, col=i)
        fig.add_scatter(x=g["gap"], y=g["comparison"], mode="markers", row=1, col=i,
                        error_x=dict(array=g["high"] - g["gap"], arrayminus=g["gap"] - g["low"], symmetric=False,
                                     thickness=2, width=0, color=SUBJECT_COLOR[s]),
                        marker=dict(size=12, color=np.where(weak, "#fff", SUBJECT_COLOR[s]),
                                    line=dict(color=SUBJECT_COLOR[s], width=2)),
                        customdata=np.stack([g["low"], g["high"], g["d"], g["size"], g["n_a"], g["n_b"]], axis=-1),
                        hovertemplate="<b>%{y}</b><br>gap %{x:+.2f} points (%{customdata[0]:.2f} to %{customdata[1]:.2f})"
                                      "<br>Cohen's d %{customdata[2]:.2f}, %{customdata[3]}"
                                      "<br>n = %{customdata[4]} and %{customdata[5]}<extra>" + s + "</extra>")
    style(fig, height=100 + 38 * len(order))
    fig.update_xaxes(title_text="Gap in mean G3 (points)", showgrid=True, gridcolor=GRID, matches="x")
    fig.update_yaxes(showgrid=False, tickfont_color=INK, categoryorder="array", categoryarray=order)
    _left_titles(fig)
    return fig


def correlation_dots(df):
    fig = go.Figure()
    table = pd.DataFrame({s: D.spearman_with_g3(df[df.subject == s]) for s in _subjects(df)})
    table = table.loc[table.mean(axis=1).sort_values().index]
    fig.add_vline(x=0, line=dict(color="#9aa6bb", width=1.2))
    for name, row in table.iterrows():
        fig.add_scatter(x=[min(0, row.min()), max(0, row.max())], y=[name, name], mode="lines", hoverinfo="skip",
                        line=dict(color="#dfe4ee", width=3), showlegend=False)
    for s in table.columns:
        fig.add_scatter(x=table[s], y=table.index, mode="markers", name=s,
                        marker=dict(size=12, color=SUBJECT_COLOR[s], line=dict(color="#fff", width=1.5)),
                        hovertemplate="%{y}: %{x:+.2f}<extra>" + s + "</extra>")
    style(fig, height=470)
    fig.update_xaxes(title_text="Spearman correlation with G3 (-1 to +1)", range=[-0.55, 0.55], showgrid=True, gridcolor=GRID)
    fig.update_yaxes(showgrid=False, tickfont_color=INK, categoryorder="array", categoryarray=list(table.index))
    return fig


def corr_matrix(df, subject):
    cols = {"G1": "G1", "G2": "G2", "G3": "G3", **D.CORR_FIELDS}
    ranks = df.loc[df.subject == subject, list(cols)].rename(columns=cols).rank().corr()
    lower = ranks.where(np.tril(np.ones(ranks.shape, bool), -1)).iloc[1:, :-1]
    fig = go.Figure(go.Heatmap(z=lower, x=lower.columns, y=lower.index, colorscale=DIVERGE, zmin=-1, zmax=1,
                               xgap=2, ygap=2, texttemplate="%{z:.1f}", textfont=dict(size=11), hoverongaps=False,
                               colorbar=dict(thickness=10, outlinewidth=0, len=0.7),
                               hovertemplate="%{x} and %{y}<br>Spearman %{z:.2f}<extra></extra>"))
    style(fig, height=540)
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(tickangle=-40)
    return fig


def violins(df, col, value):
    names = D.FACTORS[col][1]
    fig = go.Figure()
    subs = _subjects(df)
    keep = D.group_stats(df, col, value)
    for i, s in enumerate(subs):
        ok = keep.loc[keep.subject == s, col]
        part = df[(df.subject == s) & df[col].isin(ok)]
        side = "both" if len(subs) == 1 else ("negative", "positive")[i]
        fig.add_violin(x=part[col].map(names), y=part[value], name=s, side=side, line=dict(color=SUBJECT_COLOR[s], width=1.6),
                       fillcolor=rgba(SUBJECT_COLOR[s], 0.28), meanline_visible=True, points=False, spanmode="hard",
                       scalemode="width", width=0.82, hoveron="violins")
    style(fig, height=420, violinmode="overlay")
    fig.update_xaxes(type="category", categoryorder="array", categoryarray=[n for n in names.values()],
                     title_text=D.FACTORS[col][0])
    fig.update_yaxes(title_text=D.OUTCOMES[value])
    return fig


# ---------------------------------------------------------------- lower grades
def upset(combos, indicators):
    """Bars on top (how common), dot matrix below (which indicators are combined)."""
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.6, 0.4], vertical_spacing=0.03)
    x = list(range(len(combos)))
    fig.add_bar(x=x, y=combos["share_low"], row=1, col=1, name="Lower-grade records (0-9)",
                marker=dict(color=ALERT, cornerradius=4), text=[f"{v:.0f}%" for v in combos["share_low"]],
                textposition="outside", cliponaxis=False,
                customdata=np.stack([combos["n_low"], combos["n_all"], combos["rate"]], axis=-1),
                hovertemplate="%{y:.1f}% of lower-grade records (%{customdata[0]})<br>%{customdata[1]} records have this "
                              "combination;<br>%{customdata[2]:.0f}% of them are in the lower range<extra></extra>")
    fig.add_bar(x=x, y=combos["share_other"], row=1, col=1, name="All other records (10-20)",
                marker=dict(color="#a3b4cc", cornerradius=4),
                hovertemplate="%{y:.1f}% of records graded 10-20<extra></extra>")
    k = len(indicators)
    fig.add_scatter(x=[i for i in x for _ in range(k)], y=indicators * len(x), mode="markers", row=2, col=1,
                    marker=dict(size=13, color="#e3e8f1"), hoverinfo="skip", showlegend=False)
    for i, (_, row) in enumerate(combos.iterrows()):
        on = [ind for ind in indicators if row[ind]]
        fig.add_scatter(x=[i] * len(on), y=on, mode="lines+markers", row=2, col=1, hoverinfo="skip", showlegend=False,
                        line=dict(color=INK, width=2.5), marker=dict(size=13, color=INK))
    style(fig, height=300 + 32 * k, legend=True, bargroupgap=0.06)
    fig.update_xaxes(showticklabels=False, showline=False)
    fig.update_yaxes(title_text="Share of group (%)", row=1, col=1)
    fig.update_yaxes(showgrid=False, tickfont_color=INK, categoryorder="array", categoryarray=indicators[::-1], row=2, col=1)
    return fig


def paths(df, cols):
    """Parallel categories: follow lower-grade records through several fields."""
    dims = []
    for c in cols:
        names = D.FACTORS[c][1]
        present = [k for k in names if (df[c] == k).any()]
        dims.append(go.parcats.Dimension(values=df[c], label=D.FACTORS[c][0], categoryarray=present,
                                         ticktext=[names[k] for k in present]))
    dims.append(go.parcats.Dimension(values=df["lower_grade"].astype(int), label="Final grade", categoryarray=[1, 0],
                                     ticktext=["0-9", "10-20"]))
    fig = go.Figure(go.Parcats(dimensions=dims, line=dict(color=df["lower_grade"].astype(int), cmin=0, cmax=1,
                                                          colorscale=[[0, "#cbd5e5"], [1, ALERT]], shape="hspline"),
                               hoverinfo="count+probability", bundlecolors=True, arrangement="freeform",
                               labelfont=dict(size=13, color=INK), tickfont=dict(size=12, color=INK)))
    style(fig, height=420, margin=dict(l=70, r=60, t=36, b=14))
    return fig
