"""Small HTML and layout building blocks shared by the sections.

Sections decide WHAT goes on the page; this module knows HOW a card, a legend or an icon is drawn.
Styling itself lives in assets/style.css.
"""
from __future__ import annotations

from contextlib import contextmanager
from html import escape
from pathlib import Path
from typing import Iterator, NamedTuple, Sequence

import streamlit as st

_ASSETS = Path(__file__).parent / "assets"

# Inner SVG of each icon (24 x 24 grid, drawn with a 2px stroke).
_ICONS = {
    "thumbs_up": '<path d="M14 9V5a3 3 0 0 0-3-3l-4 9v11h11.28a2 2 0 0 0 2-1.7l1.38-9a2 2 0 0 0-2-2.3zM7 22H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3"/>',
    "message": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    "trend_down": '<path d="M23 18l-9.5-9.5-5 5L1 6"/><path d="M17 18h6v-6"/>',
    "minus": '<path d="M5 12h14"/>',
}


def inject_css() -> None:
    """Load the dashboard stylesheet once per page run."""
    css = (_ASSETS / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def logo_svg() -> str:
    """Inline logo (placeholder mark in assets/logo.svg; replace the file to change it)."""
    return (_ASSETS / "logo.svg").read_text(encoding="utf-8")


def icon(name: str) -> str:
    return f'<svg viewBox="0 0 24 24">{_ICONS[name]}</svg>'


def html(markup: str) -> None:
    """Render an HTML snippet. Lines are joined first, because indented lines would be read as code."""
    compact = "".join(line.strip() for line in markup.strip().splitlines())
    st.markdown(compact, unsafe_allow_html=True)


def plot(figure, key: str) -> None:
    """Draw a Plotly figure full width, with the dashboard's own look (not Streamlit's theme)."""
    st.plotly_chart(figure, width="stretch", theme=None, config={"displayModeBar": False}, key=key)


def section_label(text: str) -> None:
    """Small white heading above a block of cards."""
    html(f'<div class="section-label">{escape(text)}</div>')


def empty_message(markup: str) -> None:
    """Shown inside a card instead of a chart when the filters leave too few reviews. Trusted HTML."""
    html(f'<div class="empty-note">{markup}</div>')


# ---------------------------------------------------------------------------------------------
# Chart card with a title and an optional legend
# ---------------------------------------------------------------------------------------------
class LegendItem(NamedTuple):
    kind: str            # "line" = coloured bar, "ring" = open circle, "dot" = solid circle
    label: str
    color: str | None = None


def _legend_html(items: Sequence[LegendItem]) -> str:
    parts = []
    for item in items:
        if item.kind == "line":
            parts.append(f'<span><i style="background:{item.color}"></i>{escape(item.label)}</span>')
        elif item.kind == "ring":
            parts.append(f'<span><b class="ring"></b>{escape(item.label)}</span>')
        else:
            parts.append(f'<span><b class="ring solid"></b>{escape(item.label)}</span>')
    # The row is always drawn, even when empty, so charts in neighbouring cards line up.
    return f'<div class="legend">{"".join(parts)}</div>'


@contextmanager
def chart_card(key: str, title: str, legend: Sequence[LegendItem] = ()) -> Iterator[None]:
    """White card: title, legend row, then whatever the caller draws inside."""
    with st.container(key=f"card-{key}"):
        # A div, not an h3: Streamlit restyles headings and would override the title colour.
        html(f'<div class="card-title">{escape(title)}</div>{_legend_html(legend)}')
        yield


# ---------------------------------------------------------------------------------------------
# KPI card
# ---------------------------------------------------------------------------------------------
def kpi_card_html(*, icon_name: str, title: str, subtitle: str, value: str,
                  negative: bool = False, chip: str | None = None, chip_tone: str = "") -> str:
    """Top part of a KPI card: a fixed-height head (icon tile, title, subtitle, big value) and a chip row.

    The head and the chip row have fixed heights in style.css, so the four cards line up. The chip row is
    drawn even without a chip (the first card puts its popup button there, see style.css).
    """
    tone = " neg" if negative else ""
    chip_html = f'<span class="chip {chip_tone}">{escape(chip)}</span>' if chip else ""
    row = f'<div class="kpi-chip-row">{chip_html}</div>'
    return (
        f'<div class="kpi-head"><div class="kpi-top"><span class="kpi-icon{tone}">{icon(icon_name)}</span>'
        f'<div><div class="kpi-title">{escape(title)}</div><div class="kpi-sub">{escape(subtitle)}</div></div></div>'
        f'<div class="kpi-value">{escape(value)}</div></div>{row}'
    )


# ---------------------------------------------------------------------------------------------
# Recommendation panel and sidebar notes
# ---------------------------------------------------------------------------------------------
def recommendation_html(items: Sequence[tuple[str, str, str | None]], tag_label: dict[str, str], next_step: str) -> str:
    """Panel of actions: (tag, headline, optional reason) rows plus one next-step box. Text is escaped."""
    rows = []
    for tag, headline, reason in items:
        reason_html = f"<p>{escape(reason)}</p>" if reason else ""
        rows.append(
            f'<li><span class="tag {tag}">{escape(tag_label[tag])}</span>'
            f"<div><h5>{escape(headline)}</h5>{reason_html}</div></li>"
        )
    return (
        '<div class="reco"><h4>Recommendation</h4>'
        f'<ul class="recs">{"".join(rows)}</ul>'
        f'<div class="next"><b>Next step:</b> {escape(next_step)}</div></div>'
    )


def airline_groups_html(groups: Sequence[tuple[str, str, Sequence[str]]]) -> str:
    """Legend of the comparison groups: (colour, name, airlines). Airlines are listed under their group."""
    rows = []
    for color, name, airlines in groups:
        detail = f"<span>{escape(', '.join(airlines))}</span>" if airlines else ""
        rows.append(f'<div class="gi"><i style="background:{color}"></i><b>{escape(name)}</b>{detail}</div>')
    return "".join(rows)
