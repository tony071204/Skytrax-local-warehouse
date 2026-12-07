"""Charts for "Which Cabins Fall Short?" and "Which Services Fall Short?"."""
from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from .. import config
from ..formatting import signed
from .common import VALUE_FONT, axis, base_layout, hover_label


def cabin_bars(table: pd.DataFrame) -> go.Figure | None:
    """% of reviews that recommend, by cabin, for the three groups.

    `table` is indexed by (group, cabin) with `reviews` and `recommend_pct` (NaN under 20 reviews).
    A cabin is drawn when at least one group has a value; a missing bar means that group has too few reviews.
    """
    def value(group: str, cabin: str, column: str):
        return table[column].get((group, cabin), float("nan"))

    cabins = [c for c in config.CABIN_BAR_ORDER
              if any(pd.notna(value(g, c, "recommend_pct")) for g in config.GROUP_BAR_ORDER)]
    if not cabins:
        return None
    names = [config.CABIN_LABEL[c] for c in cabins]

    figure = go.Figure()
    for group in (config.LEADERS, config.BA, config.PEERS):
        color, label = config.GROUP_COLOR[group], config.GROUP_LABEL[group]
        rates = [value(group, c, "recommend_pct") for c in cabins]
        figure.add_trace(go.Bar(
            orientation="h", name=label, y=names, x=rates, marker_color=color,
            text=["" if pd.isna(r) else f"{r:.0f}%" for r in rates], textposition="outside",
            cliponaxis=False, textfont=VALUE_FONT,
            hovertext=["" if pd.isna(r) else
                       f"<b>{label}</b> · {n}<br>{config.RATE_LABEL}: {r:.1f}%<br>{int(value(group, c, 'reviews')):,} reviews"
                       for r, n, c in zip(rates, names, cabins)],
            hovertemplate="%{hovertext}<extra></extra>", hoverlabel=hover_label(color)))
    figure.update_layout(
        **base_layout(
            height=config.CHART_HEIGHT["cabin"], barmode="group", bargap=0.3, bargroupgap=0.06,
            xaxis=axis(config.RATE_LABEL, range=[0, 100], tickvals=[0, 20, 40, 60, 80, 100], ticksuffix="%"),
            yaxis=axis("Cabin", autorange="reversed"),
        )
    )
    return figure


def service_gap_bars(means: pd.DataFrame) -> go.Figure | None:
    """Average rating by service area: British Airways next to Global Leader Airlines, biggest gap first.

    `means` is indexed by (group, service area) with `mean` and `rated_reviews`. A service area is left
    out when either group has fewer than 20 ratings. Returns None if fewer than two areas remain.
    """
    rows = []
    for area in config.CORE_SERVICES:
        if (config.BA, area) not in means.index or (config.LEADERS, area) not in means.index:
            continue
        ba, leaders = means.loc[(config.BA, area)], means.loc[(config.LEADERS, area)]
        if pd.isna(ba["mean"]) or pd.isna(leaders["mean"]):
            continue
        rows.append({"area": area, "ba": ba["mean"], "le": leaders["mean"], "n_ba": int(ba["rated_reviews"]),
                     "n_le": int(leaders["rated_reviews"]), "gap": leaders["mean"] - ba["mean"]})
    if len(rows) < 2:
        return None
    rows.sort(key=lambda r: r["gap"], reverse=True)
    labels = [config.SERVICE_LABEL_WRAPPED[r["area"]] for r in rows]

    figure = go.Figure()
    for key, group in (("ba", config.BA), ("le", config.LEADERS)):
        color = config.GROUP_COLOR[group]
        figure.add_trace(go.Bar(
            name=config.GROUP_LABEL[group], x=labels, y=[r[key] for r in rows], marker_color=color,
            text=[f"{r[key]:.2f}" for r in rows], textposition="outside", cliponaxis=False, textfont=VALUE_FONT,
            hovertext=[
                f"<b>{config.SERVICE_LABEL[r['area']]}</b><br>"
                f"{config.GROUP_LABEL[config.BA]}: {r['ba']:.2f} ({r['n_ba']:,} ratings)<br>"
                f"{config.GROUP_LABEL[config.LEADERS]}: {r['le']:.2f} ({r['n_le']:,} ratings)<br>"
                f"<b>Gap: {signed(r['gap'])}</b>" for r in rows],
            hovertemplate="%{hovertext}<extra></extra>", hoverlabel=hover_label(color)))
    figure.update_layout(
        **base_layout(
            height=config.CHART_HEIGHT["service_gap"], barmode="group", bargap=0.3, bargroupgap=0.06,
            xaxis=axis("Service area", categoryorder="array", categoryarray=labels, ticks=""),
            yaxis=axis("Average rating (1 = worst, 5 = best)", range=[0, 5.2], tickvals=[0, 1, 2, 3, 4, 5]),
        )
    )
    return figure
