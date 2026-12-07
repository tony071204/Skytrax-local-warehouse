"""Charts for "Has British Airways Recovered from Covid?": yearly trend and before / after dots."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from .. import config
from ..formatting import signed
from .common import VALUE_FONT, axis, base_layout, hover_label

_X_RANGE = [2015.5, 2026.5]


# ---------------------------------------------------------------------------------------------
# British Airways by year: recommend rate (top) and number of reviews (bottom)
# ---------------------------------------------------------------------------------------------
def ba_trend(years: list[int], rates: list[float], reviews: list[int]) -> go.Figure:
    """Two stacked panels sharing one year axis, with Covid and the two benchmark periods shaded."""
    rate_max = max(60.0, (max(rates) // 10) * 10 + 15)
    review_max = max(reviews) * 1.3

    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=years, y=rates, mode="lines+markers+text", xaxis="x", yaxis="y",
            text=[f"{value:.0f}%" for value in rates], textposition="top center", textfont=VALUE_FONT,
            line={"color": config.BLUE, "width": 2.5}, marker={"color": config.BLUE, "size": 7},
            customdata=reviews, cliponaxis=False, hoverlabel=hover_label(config.BLUE),
            hovertemplate=f"<b>%{{x}}</b><br>{config.RATE_LABEL}: %{{y:.1f}}%<br>%{{customdata:,}} reviews<extra></extra>",
        )
    )
    figure.add_trace(
        go.Bar(
            x=years, y=reviews, xaxis="x2", yaxis="y2", marker_color=config.LIGHT_BLUE,
            text=[f"{value:,}" for value in reviews], textposition="outside", textfont=VALUE_FONT,
            cliponaxis=False, hoverlabel=hover_label(config.LIGHT_BLUE),
            hovertemplate="<b>%{x}</b><br>%{y:,} reviews<extra></extra>",
        )
    )
    shapes = [
        {"type": "rect", "xref": "x", "yref": "paper", "x0": x0, "x1": x1, "y0": 0, "y1": 1,
         "fillcolor": color, "opacity": opacity, "line": {"width": 0}, "layer": "below"}
        for _, x0, x1, color, opacity in config.TREND_BANDS
    ]
    band_titles = [
        {"xref": "x", "yref": "paper", "x": (x0 + x1) / 2, "y": 1.05, "showarrow": False,
         "text": f"<b>{label}</b>", "font": {"size": 13, "color": config.TREND_BAND_LABEL_COLOR[label]}}
        for label, x0, x1, _, _ in config.TREND_BANDS
    ]
    figure.update_layout(
        **base_layout(
            height=config.CHART_HEIGHT["trend"],
            margin={"l": 10, "r": 24, "t": 34, "b": 10},
            bargap=0.45,
            xaxis=axis(None, domain=[0, 1], anchor="y", range=_X_RANGE, dtick=1, showticklabels=False, showline=False),
            xaxis2=axis("Year flown", domain=[0, 1], anchor="y2", range=_X_RANGE, dtick=1),
            yaxis=axis(config.RATE_LABEL, domain=[0.42, 1], range=[0, rate_max],
                       tickvals=[v for v in (0, 20, 40, 60, 80) if v <= rate_max], ticksuffix="%"),
            yaxis2=axis("Number of reviews", domain=[0, 0.27], range=[0, review_max], tickformat=",d"),
            shapes=shapes,
            annotations=band_titles,
        )
    )
    return figure


# ---------------------------------------------------------------------------------------------
# Before / after dots per service area, three groups side by side
# ---------------------------------------------------------------------------------------------
# Vertical offset of each group inside one service row, so the three groups never overlap.
_GROUP_OFFSET = {config.LEADERS: -0.3, config.BA: 0.0, config.PEERS: 0.3}


def service_dumbbell(before: pd.DataFrame, after: pd.DataFrame) -> go.Figure | None:
    """Ring = rating before Covid, solid dot = rating since 2023, joined by a line that stops at the ring edge.

    `before` and `after` are indexed by (group, service area) with columns `mean` and `rated_reviews`.
    A service is drawn for a group only when both periods rest on enough ratings. Returns None if nothing is left.
    """
    services = list(config.CORE_SERVICES)
    figure = go.Figure()
    drawn = False

    for group, offset in _GROUP_OFFSET.items():
        color, label = config.GROUP_COLOR[group], config.GROUP_LABEL[group]
        rows = []
        for index, area in enumerate(services):
            if (group, area) not in before.index or (group, area) not in after.index:
                continue
            pre, post = before.loc[(group, area)], after.loc[(group, area)]
            if pd.isna(pre["mean"]) or pd.isna(post["mean"]):
                continue
            rows.append({"area": area, "y": index + offset, "pre": pre["mean"], "post": post["mean"],
                         "n_pre": int(pre["rated_reviews"]), "n_post": int(post["rated_reviews"])})
        if not rows:
            continue
        drawn = True
        tips = [
            f"<b>{label}</b> · {config.SERVICE_LABEL[r['area']]}<br>"
            f"2016-19: {r['pre']:.2f} ({r['n_pre']:,} ratings)<br>"
            f"2023 onwards: {r['post']:.2f} ({r['n_post']:,} ratings)<br>"
            f"<b>Change: {signed(r['post'] - r['pre'])}</b>"
            for r in rows
        ]
        line_x, line_y = [], []
        for r in rows:  # None breaks the line between rows
            line_x += [r["pre"], r["post"], None]
            line_y += [r["y"], r["y"], None]
        figure.add_trace(go.Scatter(x=line_x, y=line_y, mode="lines", line={"color": color, "width": 3},
                                    hoverinfo="skip"))
        # ring: the white fill hides the line inside the circle, so the line only touches its edge
        figure.add_trace(go.Scatter(
            x=[r["pre"] for r in rows], y=[r["y"] for r in rows], mode="markers",
            marker={"symbol": "circle", "size": 12, "color": "#FFFFFF", "line": {"width": 2.5, "color": color}},
            hovertext=tips, hovertemplate="%{hovertext}<extra></extra>", hoverlabel=hover_label(color)))
        figure.add_trace(go.Scatter(
            x=[r["post"] for r in rows], y=[r["y"] for r in rows], mode="markers+text",
            marker={"symbol": "circle", "size": 12, "color": color},
            text=[f"{r['post']:.2f}" for r in rows],
            textposition=["middle left" if r["post"] < r["pre"] else "middle right" for r in rows],
            textfont={"size": 12, "color": color}, cliponaxis=False,
            hovertext=tips, hovertemplate="%{hovertext}<extra></extra>", hoverlabel=hover_label(color)))
    if not drawn:
        return None

    separators = [
        {"type": "line", "xref": "paper", "yref": "y", "x0": 0, "x1": 1, "y0": i + 0.5, "y1": i + 0.5,
         "line": {"color": config.AXIS_LINE, "width": 1, "dash": "dot"}}
        for i in range(len(services) - 1)
    ]
    figure.update_layout(
        **base_layout(
            height=config.CHART_HEIGHT["dumbbell"],
            shapes=separators,
            xaxis=axis("Average rating (1 = worst, 5 = best)", range=[1.4, 4.5],
                       tickvals=[2, 2.5, 3, 3.5, 4], tickformat=".1f"),
            yaxis=axis("Service area", range=[len(services) - 0.45, -0.55], tickvals=list(range(len(services))),
                       ticktext=[config.SERVICE_LABEL_WRAPPED[a] for a in services]),
        )
    )
    return figure
