"""Sections 3 and 4, "Which Cabins Fall Short?" and "Which Services Fall Short?"."""
from __future__ import annotations

from .. import config, metrics, ui
from ..charts import gaps as charts
from ..data import DashboardData
from ..filters import Filters

_GROUP_LEGEND = (
    ui.LegendItem("line", config.GROUP_LABEL[config.LEADERS], config.TEAL),
    ui.LegendItem("line", config.GROUP_LABEL[config.BA], config.BLUE),
    ui.LegendItem("line", config.GROUP_LABEL[config.PEERS], config.AMBER),
)
_BA_VS_LEADERS_LEGEND = (
    ui.LegendItem("line", config.GROUP_LABEL[config.BA], config.BLUE),
    ui.LegendItem("line", config.GROUP_LABEL[config.LEADERS], config.TEAL),
)


def render_cabins(data: DashboardData, f: Filters) -> None:
    """Section 3: follows Traveller type and Year flown; every cabin is shown, so the Cabin filter is not used."""
    ui.section_label(config.SECTION_CABINS)
    with ui.chart_card("cabins", config.TITLE_CABINS, _GROUP_LEGEND):
        figure = charts.cabin_bars(metrics.cabin_totals(f))
        if figure is None:
            ui.empty_message("<b>Fewer than 20 reviews</b> in every cabin for this selection. Widen the filters.")
        else:
            ui.plot(figure, "cabins")


def render_services(data: DashboardData, f: Filters) -> None:
    """Section 4: British Airways against Global Leader Airlines for the chosen cabin(s) and years."""
    ui.section_label(config.SECTION_SERVICES)
    means = metrics.service_means(f, metrics.selected_years(f))
    with ui.chart_card("services", config.TITLE_SERVICES, _BA_VS_LEADERS_LEGEND):
        figure = charts.service_gap_bars(means)
        if figure is None:
            ui.empty_message("<b>Fewer than 20 ratings</b> per service area for this selection. Widen the filters.")
        else:
            ui.plot(figure, "services")
