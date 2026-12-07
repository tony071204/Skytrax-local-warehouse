"""Charts for "Recommendation Overview": group bars, KPI area charts and the service-ratings popup."""
from __future__ import annotations

from typing import Callable, Sequence

import pandas as pd
import plotly.graph_objects as go

from .. import config
from .common import VALUE_FONT, axis, base_layout, count_text, hover_label


# ---------------------------------------------------------------------------------------------
# Group bars (recommend rate, review count)
# ---------------------------------------------------------------------------------------------
def _group_bars(totals: pd.DataFrame, column: str, text: Callable[[float], str],
                tip: Callable[[str, pd.Series], str], x_axis: dict) -> go.Figure:
    """One horizontal bar per group that has a value; groups with too few reviews are left out."""
    rows = totals.loc[list(config.GROUP_BAR_ORDER)]
    rows = rows[rows[column].notna() & (rows["reviews"] >= config.MIN_REVIEWS)]
    figure = go.Figure(
        go.Bar(
            orientation="h",
            y=[config.GROUP_LABEL[group] for group in rows.index],
            x=rows[column],
            marker_color=[config.GROUP_COLOR[group] for group in rows.index],
            text=[text(value) for value in rows[column]],
            textposition="outside",
            cliponaxis=False,
            textfont=VALUE_FONT,
            hovertext=[tip(group, row) for group, row in rows.iterrows()],
            hovertemplate="%{hovertext}<extra></extra>",
            hoverlabel=hover_label(config.BLUE),
        )
    )
    figure.update_layout(
        **base_layout(
            height=config.CHART_HEIGHT["group_bars"],
            bargap=0.4,
            xaxis=x_axis,
            yaxis=axis("Airline group", autorange="reversed"),
        )
    )
    return figure


def recommend_rate_bars(totals: pd.DataFrame) -> go.Figure:
    """% of reviews that recommend, one bar per group."""
    return _group_bars(
        totals, "recommend_pct",
        text=lambda value: f"{value:.0f}%",
        tip=lambda group, row: f"<b>{config.GROUP_LABEL[group]}</b><br>{config.RATE_LABEL}: {row.recommend_pct:.1f}%",
        x_axis=axis(config.RATE_LABEL, range=[0, 80], tickvals=[0, 20, 40, 60, 80], ticksuffix="%"),
    )


def review_count_bars(totals: pd.DataFrame) -> go.Figure:
    """Number of reviews, one bar per group."""
    return _group_bars(
        totals, "reviews",
        text=lambda value: count_text(int(value)),
        tip=lambda group, row: f"<b>{config.GROUP_LABEL[group]}</b><br>{count_text(int(row.reviews))} reviews",
        x_axis=axis("Number of reviews", range=[0, float(totals["reviews"].max()) * 1.18], tickformat=",d"),
    )


# ---------------------------------------------------------------------------------------------
# KPI area chart
# ---------------------------------------------------------------------------------------------
def sparkline(years: Sequence[int], values: Sequence[float], *, color: str, fill: str,
              tip: Callable[[int, float], str]) -> go.Figure:
    """Small area chart under a KPI card: one value per year (NaN = no point), no value axis."""
    values = [None if pd.isna(v) else float(v) for v in values]
    present = [v for v in values if v is not None]
    low, high = (min(0.0, *present), max(0.0, *present)) if present else (0.0, 1.0)
    pad = (high - low) * 0.12 or 1.0
    first, last = int(min(years)), int(max(years))

    figure = go.Figure(
        go.Scatter(
            x=list(years), y=values, mode="lines", fill="tozeroy", fillcolor=fill,
            line={"color": color, "width": 2}, connectgaps=False,
            hovertext=["" if v is None else tip(int(year), v) for year, v in zip(years, values)],
            hovertemplate="%{hovertext}<extra></extra>",
            hoverlabel=hover_label(color),
        )
    )
    figure.update_layout(
        **base_layout(
            height=config.CHART_HEIGHT["sparkline"],
            margin={"l": 10, "r": 10, "t": 6, "b": 22},
            hovermode="x",
            xaxis={
                "range": [first - 0.6, last + 0.6],
                "tickvals": [first, (first + last) // 2, last],
                "tickfont": {"size": 11, "color": config.TEXT_SECONDARY},
                "showgrid": False, "zeroline": False, "showline": False, "ticks": "", "fixedrange": True,
            },
            yaxis={"visible": False, "fixedrange": True, "range": [low - (pad if low < 0 else 0), high + pad]},
        )
    )
    return figure


# ---------------------------------------------------------------------------------------------
# Service-ratings popup (opened from the first KPI card)
# ---------------------------------------------------------------------------------------------
def rating_bars(labels: Sequence[str], values: Sequence[float], counts: Sequence[int], height: int) -> go.Figure:
    """Horizontal bars of average ratings on a 0-5 scale, value printed at the end of each bar."""
    figure = go.Figure(
        go.Bar(
            orientation="h", y=list(labels), x=list(values), marker_color=config.BLUE,
            text=[f"{value:.2f}" for value in values], textposition="outside", cliponaxis=False,
            textfont=VALUE_FONT,
            hovertext=[f"<b>{label}</b><br>{value:.2f} ({count:,} ratings)"
                       for label, value, count in zip(labels, values, counts)],
            hovertemplate="%{hovertext}<extra></extra>", hoverlabel=hover_label(config.BLUE),
        )
    )
    figure.update_layout(
        **base_layout(
            height=height,
            margin={"l": 160, "r": 30, "t": 6, "b": 6},
            bargap=0.35,
            xaxis={"range": [0, 5], "visible": False, "fixedrange": True},
            yaxis=axis(None, autorange="reversed", showline=False, automargin=False),
        )
    )
    return figure
