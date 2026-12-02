from html import escape
from textwrap import wrap

import numpy as np
import plotly.graph_objects as go
from sklearn.decomposition import PCA

from .models import Article, Cluster


COLORS = ("#007B73", "#B05A24", "#565D9B", "#AE4769", "#38764D", "#82602C", "#2670A1", "#84578D")
SYMBOLS = ("circle", "diamond", "square", "triangle-up", "cross", "hexagon", "triangle-down", "star")


# def pca_2d(x: np.ndarray) -> np.ndarray:
#     coords = np.zeros((len(x), 2))
#     if len(x) > 1 and not np.all(x == x[0]):
#         dimensions = min(2, *x.shape)
#         coords[:, :dimensions] = PCA(n_components=dimensions).fit_transform(x)
#     return coords

def pca_2d(x: np.ndarray) -> np.ndarray:
    coords = np.zeros((len(x), 2))
    degenerate = len(x) <= 1 or np.all(x == x[0])
    if not degenerate:
        dimensions = min(2, *x.shape)
        coords[:, :dimensions] = PCA(n_components=dimensions).fit_transform(x)
    elif len(x) > 1:
        # Vektor identik/nyaris identik (artikel kembar atau sangat pendek) -
        # beri jitter kecil agar titik tidak bertumpuk 100% dan tetap terlihat sebagai sebaran.
        rng = np.random.RandomState(0)
        coords += rng.normal(scale=1e-3, size=coords.shape)
    return coords


def scatter_figure(x: np.ndarray, articles: list[Article], clusters: list[Cluster]) -> go.Figure:
    """Petakan setiap artikel dalam dua komponen utama dengan penanda per kelompok."""
    xy = pca_2d(x)
    labels = np.array([article.cluster_id for article in articles])
    fig = go.Figure()
    for group in clusters:
        members = np.flatnonzero(labels == group.id)
        # Plotly supports HTML in tooltips. Only insert our own breaks into escaped titles.
        titles = ["<br>".join(escape(line) for line in wrap(articles[i].title, 38)) for i in members]
        number = f"Kelompok {group.id + 1}"
        name = number if group.label == number else f"{number} · {group.label}"
        legend_name = "<br>".join(escape(line) for line in wrap(name, 36))
        fig.add_scatter(
            x=xy[members, 0], y=xy[members, 1],
            mode="markers", name=legend_name,
            text=titles, meta=escape(name),
            hovertemplate="<b>%{text}</b><br>%{meta}<extra></extra>",
            marker=dict(
                size=12, color=COLORS[group.id % len(COLORS)],
                symbol=SYMBOLS[group.id % len(SYMBOLS)], opacity=0.9,
                line=dict(color="rgba(255,255,255,0.85)", width=1),
            ),
        )
    fig.update_layout(
        height=420, margin=dict(l=8, r=8, t=12, b=20),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        showlegend=True,
        legend=dict(orientation="h", x=0, y=-0.22, yanchor="top", font=dict(size=12)),
        hoverlabel=dict(align="left"), hovermode="closest",
    )
    axis_style = dict(automargin=True, gridcolor="rgba(120,135,140,0.2)", zeroline=False, nticks=5)
    fig.update_xaxes(title_text="Komponen utama 1", **axis_style)
    fig.update_yaxes(title_text="Komponen utama 2", **axis_style)
    return fig
