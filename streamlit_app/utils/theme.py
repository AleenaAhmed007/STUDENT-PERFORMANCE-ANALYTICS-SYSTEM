"""Colours and the shared Plotly look.

Palettes were checked for colour-blind separation and contrast on a white background.
"""
import plotly.graph_objects as go

SUBJECT_COLOR = {"Math": "#4f46e5", "Portuguese": "#0d9488"}
ALERT = "#e5484d"            # lower-grade range only
INK, MUTED, GRID = "#16213a", "#66718a", "#e8ecf3"
# Ordered bands: the lower band is highlighted, the rest is one hue from light to dark
BAND_COLOR = {"Fail (0-9)": ALERT, "Sufficient (10-11)": "#a3b4cc", "Satisfactory (12-13)": "#7d93b3",
              "Good (14-15)": "#566f96", "Excellent (16-20)": "#2f4a75"}
BLUES = [[0, "#eef3fb"], [0.25, "#cfdcf3"], [0.5, "#a3bbe6"], [0.75, "#5277bf"], [1, "#1f3f80"]]
DIVERGE = [[0, "#c9363b"], [0.25, "#ee9a9c"], [0.5, "#f1f2f5"], [0.75, "#8fa9dc"], [1, "#2c51a3"]]


def rgba(hex_color, alpha):
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return f"rgba({r},{g},{b},{alpha})"


def style(fig: go.Figure, height=360, legend=False, **layout):
    fig.update_layout(
        height=height, margin=dict(l=8, r=16, t=28, b=8), paper_bgcolor="#fff", plot_bgcolor="#fff",
        font=dict(family="Source Sans, Source Sans Pro, Segoe UI, sans-serif", size=13, color=INK),
        showlegend=legend, legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0, title=None),
        hoverlabel=dict(bgcolor="#fff", bordercolor="#c9d1e0", font=dict(color=INK, size=13)),
        bargap=0.28, dragmode=False)
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor="#cbd3e1", tickfont_color=MUTED,
                     title_font=dict(size=12.5, color=MUTED), automargin=True)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, tickfont_color=MUTED,
                     title_font=dict(size=12.5, color=MUTED), automargin=True)
    fig.update_annotations(font_color=INK)
    fig.update_layout(**layout)
    return fig
