"""Section 5, "What Makes Passengers Say Yes?": which service area decides the recommendation."""
from __future__ import annotations

from .. import config, metrics, ui
from ..charts import drivers as charts
from ..data import DashboardData
from ..filters import Filters


def render(data: DashboardData, f: Filters) -> None:
    ui.section_label(config.SECTION_DRIVERS)
    with ui.chart_card("drivers", config.TITLE_DRIVERS):
        if f.cabin is not None and f.cabin not in config.DRIVER_CABINS:
            ui.empty_message(
                f"<b>{config.CABIN_LABEL[f.cabin]} does not have enough reviews</b> for this analysis. "
                "Choose Economy, Business or All cabins."
            )
            return
        figure = charts.driver_heatmap(metrics.driver_table(f))
        if figure is None:
            ui.empty_message("<b>Not enough reviews</b> for this selection. Widen the filters. "
                             "This analysis uses flights from 2018.")
        else:
            ui.plot(figure, "drivers")
