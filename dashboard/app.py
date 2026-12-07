"""British Airways Service Gap Analysis: Streamlit entry point.

This file only wires the pieces together, in the order they appear on the page:

    load data -> sidebar (logo, airline groups, filters) -> title, recommendation, five sections

Run from this folder:   .venv/bin/streamlit run app.py
"""
from html import escape

import streamlit as st

from skytrax_dashboard import config, ui
from skytrax_dashboard.data import load_dashboard_data
from skytrax_dashboard.filters import render_sidebar
from skytrax_dashboard.sections import covid, drivers, gaps, header, position, story

st.set_page_config(page_title=config.APP_TITLE, page_icon="✈", layout="wide", initial_sidebar_state="expanded")
ui.inject_css()

data = load_dashboard_data()


def _airline_groups() -> str:
    """Group legend for the sidebar; the airline lists come from rpt_airline_groups."""
    members = data.airline_groups.groupby("comparison_group")["airline_name"].apply(lambda s: sorted(s))
    return ui.airline_groups_html([
        (config.BLUE, config.GROUP_LABEL[config.BA], []),
        (config.TEAL, config.GROUP_LABEL[config.LEADERS], members.get(config.LEADERS, [])),
        (config.AMBER, config.GROUP_LABEL[config.PEERS], members.get(config.PEERS, [])),
    ])


with st.sidebar:
    ui.html(f'<div class="side-brand">{ui.logo_svg()}<div class="slogan">{escape(config.SLOGAN)}</div></div>')
    with st.expander("Airline groups"):
        ui.html(_airline_groups())
    filters = render_sidebar(data)

header.render()
story.render()
position.render(data, filters)
covid.render(data, filters)
gaps.render_cabins(data, filters)
gaps.render_services(data, filters)
drivers.render(data, filters)
