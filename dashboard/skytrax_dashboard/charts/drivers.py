"""Chart for "What Makes Passengers Say Yes?": recommend rate by service area and star rating."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from .. import config
from .common import axis, base_layout, hover_label

_RATINGS = (1, 2, 3, 4, 5)
# Cells above this rate get white text so they stay readable on the dark end of the colour scale.
_DARK_TEXT_ABOVE = 45
_COLOR_SCALE_MAX = 80


def driver_heatmap(table: pd.DataFrame) -> go.Figure | None:
    """One row per service area (strongest driver first), one column per rating; colour and number = % recommending.

    `table` is indexed by (service area, rating) with `reviews` and `recommend_pct` (NaN under 20 reviews).
    A service area is shown only when its 1-star and 5-star cells both exist (that pair is what ranks it).
    Returns None when fewer than two areas qualify.
    """
    def cell(area: str, rating: int, column: str):
        return table[column].get((area, rating), float("nan"))

    swing = {a: cell(a, 5, "recommend_pct") - cell(a, 1, "recommend_pct") for a in config.CORE_SERVICES}
    areas = sorted((a for a in config.CORE_SERVICES if pd.notna(swing[a])), key=lambda a: swing[a], reverse=True)
    if len(areas) < 2:
        return None

    names = [config.SERVICE_LABEL[a] for a in areas]
    columns = [str(r) for r in _RATINGS]
    rate = [[cell(a, r, "recommend_pct") for r in _RATINGS] for a in areas]
    reviews = [[int(cell(a, r, "reviews")) if pd.notna(cell(a, r, "reviews")) else 0 for r in _RATINGS] for a in areas]

    tips = [[
        f"<b>{names[i]}</b> rated {r} star{'s' if r > 1 else ''}<br>{config.RATE_LABEL}: "
        f"{'–' if pd.isna(rate[i][j]) else f'{rate[i][j]:.1f}%'}<br>{reviews[i][j]:,} reviews"
        for j, r in enumerate(_RATINGS)] for i in range(len(names))]
    labels = [
        {"x": columns[j], "y": names[i], "xref": "x", "yref": "y", "showarrow": False,
         "text": "–" if pd.isna(rate[i][j]) else f"{rate[i][j]:.0f}%",
         "font": {"size": 12, "color": "#FFFFFF" if pd.notna(rate[i][j]) and rate[i][j] > _DARK_TEXT_ABOVE else config.INK}}
        for i in range(len(names)) for j in range(len(_RATINGS))
    ]
    figure = go.Figure(go.Heatmap(
        x=columns, y=names, z=rate, zmin=0, zmax=_COLOR_SCALE_MAX, xgap=3, ygap=3, showscale=False,
        colorscale=[[0, "#F1F5FA"], [1, config.BLUE]], hovertext=tips,
        hovertemplate="%{hovertext}<extra></extra>", hoverlabel=hover_label(config.BLUE)))
    figure.update_layout(
        **base_layout(
            height=config.CHART_HEIGHT["heatmap"], annotations=labels,
            xaxis=axis("Service rating (1 = worst, 5 = best)", showline=False, tickvals=columns, ticktext=columns),
            yaxis=axis("Service area", autorange="reversed", showline=False),
        )
    )
    return figure
