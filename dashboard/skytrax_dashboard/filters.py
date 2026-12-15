"""Sidebar filters: draws the widgets and returns what the viewer chose as one `Filters` value.

Widgets keep their value in st.session_state under the keys below, so "Reset all" only has to
write the default back. Empty choices fall back to "everything" instead of an empty page.
"""
from __future__ import annotations

from dataclasses import dataclass

import streamlit as st

from . import config
from .data import DashboardData

_KEY_CABIN, _KEY_TRAVELLER, _KEY_FROM, _KEY_TO = "f_cabin", "f_traveller", "f_year_from", "f_year_to"


@dataclass(frozen=True)
class Filters:
    """What the viewer chose. `cabin` is None for all cabins (otherwise a `cabin_name` value)."""

    cabin: str | None
    traveller_types: tuple[str, ...]
    year_from: int
    year_to: int

    @property
    def cabin_label(self) -> str:
        return config.ALL_CABINS if self.cabin is None else config.CABIN_LABEL[self.cabin]


def _reset(data: DashboardData) -> None:
    """Button callback: put every filter back to its default."""
    st.session_state[_KEY_CABIN] = config.ALL_CABINS
    st.session_state[_KEY_TRAVELLER] = data.traveller_types
    st.session_state[_KEY_FROM] = data.years[0]
    st.session_state[_KEY_TO] = data.years[-1]


def render_sidebar(data: DashboardData) -> Filters:
    """Draw the filter widgets inside the sidebar and return the chosen values."""
    years = data.years
    traveller_types = data.traveller_types

    head, reset = st.columns([1, 1], vertical_alignment="center")
    head.markdown('<div class="side-title">Filters</div>', unsafe_allow_html=True)
    reset.button("Reset all", key="reset_filters", type="tertiary", on_click=_reset, args=(data,))

    cabin_choice = st.pills(
        "Cabin", config.CABIN_FILTER_OPTIONS, selection_mode="single",
        default=config.ALL_CABINS, key=_KEY_CABIN,
    )
    traveller_choice = st.pills(
        "Traveller type", traveller_types, selection_mode="multi",
        default=traveller_types, key=_KEY_TRAVELLER,
    )

    st.markdown('<div class="side-label">Year flown</div>', unsafe_allow_html=True)
    first, last = st.columns(2)
    year_from = first.selectbox("From", years, index=0, key=_KEY_FROM, label_visibility="collapsed")
    year_to = last.selectbox("To", years, index=len(years) - 1, key=_KEY_TO, label_visibility="collapsed")
    if year_from > year_to:  # keep the range valid whichever box was moved last
        year_from, year_to = year_to, year_from

    cabin = None
    if cabin_choice and cabin_choice != config.ALL_CABINS:
        cabin = config.CABIN_FROM_LABEL[cabin_choice]
    return Filters(
        cabin=cabin,
        traveller_types=tuple(traveller_choice) if traveller_choice else tuple(traveller_types),
        year_from=year_from,
        year_to=year_to,
    )
