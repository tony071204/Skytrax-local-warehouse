"""Section 2, "Has British Airways Recovered from Covid?": yearly trend and before / after dots.

The two windows are fixed (flown 2016-19 and 2023 onwards), so the Year filter does not apply here.
"""
from __future__ import annotations

from .. import config, metrics, ui
from ..charts import covid as charts
from ..data import DashboardData
from ..filters import Filters

_DUMBBELL_LEGEND = (
    ui.LegendItem("line", config.GROUP_LABEL[config.LEADERS], config.TEAL),
    ui.LegendItem("line", config.GROUP_LABEL[config.BA], config.BLUE),
    ui.LegendItem("line", config.GROUP_LABEL[config.PEERS], config.AMBER),
    ui.LegendItem("ring", "2016-19"),
    ui.LegendItem("dot", "2023 onwards"),
)


def render(data: DashboardData, f: Filters) -> None:
    ui.section_label(config.SECTION_COVID)

    yearly = metrics.yearly(f, data.years)
    ba_pct = yearly.pct[config.BA].dropna()
    with ui.chart_card("trend", config.TITLE_TREND):
        if len(ba_pct) < 2:
            ui.empty_message("<b>Fewer than 20 reviews</b> in most years for this selection. Widen the filters.")
        else:
            years = ba_pct.index.tolist()
            ui.plot(charts.ba_trend(years, ba_pct.tolist(), yearly.reviews.loc[years, config.BA].astype(int).tolist()),
                    "trend")

    before_years, after_years = metrics.windows(data.years)
    before = metrics.service_means(f, before_years)
    after = metrics.service_means(f, after_years)
    with ui.chart_card("dumbbell", config.TITLE_DUMBBELL, _DUMBBELL_LEGEND):
        figure = charts.service_dumbbell(before, after)
        if figure is None:
            ui.empty_message("<b>Fewer than 20 ratings</b> in a window for this selection. Widen the filters.")
        else:
            ui.plot(figure, "dumbbell")
