"""Section 1, "Recommendation Overview": KPI cards and the two group bar charts."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from .. import config, metrics, ui
from ..charts import position as charts
from ..data import DashboardData
from ..filters import Filters
from ..formatting import signed

_BLUE_FILL = "rgba(7,90,170,.14)"
_RED_FILL = "rgba(235,34,38,.12)"
_GREY_FILL = "rgba(107,114,128,.14)"
_plot = ui.plot


@st.dialog("British Airways average rating by service area (1–5)")
def _service_ratings_dialog(means: pd.DataFrame) -> None:
    """Popup with British Airways' average rating per service area, for the current filters."""
    rows = [
        (config.SERVICE_LABEL[area], means.loc[(config.BA, area), "mean"], int(means.loc[(config.BA, area), "rated_reviews"]))
        for area in config.CORE_SERVICES
        if (config.BA, area) in means.index and pd.notna(means.loc[(config.BA, area), "mean"])
    ]
    if not rows:
        ui.empty_message("<b>Fewer than 20 ratings</b> for this selection.")
        return
    rows.sort(key=lambda item: item[1], reverse=True)
    _plot(charts.rating_bars([r[0] for r in rows], [r[1] for r in rows], [r[2] for r in rows],
                             config.CHART_HEIGHT["dialog_services"]), "dialog_services")


def _gap_tip(other: str):
    def tip(year: int, value: float) -> str:
        return f"<b>{year}</b><br>British Airways vs {config.GROUP_LABEL[other]}: {signed(value, 1)} pts"
    return tip


def _kpi_row(data: DashboardData, f: Filters, totals: pd.DataFrame) -> None:
    yearly = metrics.yearly(f, data.years).within(f.year_from, f.year_to)
    ba = totals.loc[config.BA]
    ba_pct = ba["recommend_pct"]
    years = data.years
    gaps = metrics.group_gaps(f)   # gap in points and its z score, calculated in SQL

    def gap_value(other: str) -> str:
        """The gap in points; a dash when either group has too few reviews (z is then empty)."""
        if other not in gaps.index or pd.isna(gaps.loc[other, "z"]):
            return "–"
        return f"{signed(gaps.loc[other, 'gap_pts'], 0)} pts"

    z_peers = gaps.loc[config.PEERS, "z"] if config.PEERS in gaps.index else float("nan")
    if pd.isna(z_peers):
        peers_chip, peers_tone = "Fewer than 20 reviews", ""
    elif abs(z_peers) < config.SIGNIFICANT_Z:
        peers_chip, peers_tone = "Level, within noise", ""
    else:
        peers_chip, peers_tone = "Statistically significant", "neg"

    first, second, third, fourth = st.columns(4, gap="small")
    with first, st.container(key="kpi-rate"):
        ui.html(ui.kpi_card_html(icon_name="thumbs_up", title=config.RATE_LABEL, subtitle=config.GROUP_LABEL[config.BA],
                                 value="–" if pd.isna(ba_pct) else f"{ba_pct:.0f}%"))
        if st.button("Service ratings ›", key="open_service_ratings"):
            _service_ratings_dialog(metrics.service_means(f, metrics.selected_years(f)))
        _plot(charts.sparkline(years, yearly.pct[config.BA], color=config.BLUE, fill=_BLUE_FILL,
                               tip=lambda year, v: f"<b>{year}</b><br>{v:.1f}% recommend"), "spark_rate")
    with second, st.container(key="kpi-reviews"):
        ui.html(ui.kpi_card_html(icon_name="message", title="Number of reviews", subtitle=config.GROUP_LABEL[config.BA],
                                 value=f"{int(ba['reviews']):,}"))
        _plot(charts.sparkline(years, yearly.reviews[config.BA].where(yearly.pct[config.BA].notna()),
                               color=config.BLUE, fill=_BLUE_FILL,
                               tip=lambda year, v: f"<b>{year}</b><br>{int(v):,} reviews"), "spark_reviews")
    with third, st.container(key="kpi-gap-leaders"):
        ui.html(ui.kpi_card_html(icon_name="trend_down", title=f"Gap to {config.GROUP_LABEL[config.LEADERS]}",
                                 subtitle="Difference in % recommending", value=gap_value(config.LEADERS),
                                 negative=True, chip="Qatar, Singapore, Cathay", chip_tone="neg"))
        _plot(charts.sparkline(years, yearly.gap(config.LEADERS), color=config.RED, fill=_RED_FILL,
                               tip=_gap_tip(config.LEADERS)), "spark_gap_leaders")
    with fourth, st.container(key="kpi-gap-peers"):
        ui.html(ui.kpi_card_html(icon_name="minus", title=f"Gap to {config.GROUP_LABEL[config.PEERS]}",
                                 subtitle="Difference in % recommending", value=gap_value(config.PEERS),
                                 chip=peers_chip, chip_tone=peers_tone))
        _plot(charts.sparkline(years, yearly.gap(config.PEERS), color="#6B7280", fill=_GREY_FILL,
                               tip=_gap_tip(config.PEERS)), "spark_gap_peers")


def render(data: DashboardData, f: Filters) -> None:
    ui.section_label(config.SECTION_OVERVIEW)
    totals = metrics.group_totals(f)
    if totals.loc[config.BA, "reviews"] < config.MIN_REVIEWS:
        with ui.chart_card("overview-empty", config.TITLE_RATE_BARS):
            ui.empty_message("<b>Fewer than 20 British Airways reviews</b> for this selection. Widen the filters.")
        return
    _kpi_row(data, f, totals)
    left, right = st.columns(2, gap="medium")
    with left, ui.chart_card("rate", config.TITLE_RATE_BARS):
        _plot(charts.recommend_rate_bars(totals), "bars_rate")
    with right, ui.chart_card("reviews", config.TITLE_REVIEW_BARS):
        _plot(charts.review_count_bars(totals), "bars_reviews")
