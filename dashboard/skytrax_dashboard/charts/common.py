"""Look shared by every chart: one font, one size and one colour for ticks, axis titles and values."""
from __future__ import annotations

from typing import Any

from .. import config

TICK_FONT = {"size": 13, "color": config.INK}
VALUE_FONT = {"size": 12, "color": config.INK}


def axis(title: str | None = None, **overrides: Any) -> dict[str, Any]:
    """Axis with the dashboard's look: no tick marks, no grid, a thin line, room for long labels."""
    spec: dict[str, Any] = {
        "tickfont": TICK_FONT,
        "showline": True,
        "linecolor": config.AXIS_LINE,
        "ticks": "",
        "showgrid": False,
        "zeroline": False,
        "fixedrange": True,
        "automargin": True,
    }
    if title:
        spec["title"] = {
            "text": f"<b>{title}</b>",
            "font": {"size": 12, "color": config.TEXT_SECONDARY},
            "standoff": 12,
        }
    spec.update(overrides)
    return spec


def base_layout(**overrides: Any) -> dict[str, Any]:
    """Layout shared by all charts: transparent background, one font, hover on the nearest mark."""
    layout: dict[str, Any] = {
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(0,0,0,0)",
        "font": {"family": config.FONT_FAMILY, "size": 12, "color": config.INK},
        "showlegend": False,
        "hovermode": "closest",
        "margin": {"l": 10, "r": 24, "t": 14, "b": 10},
    }
    layout.update(overrides)
    return layout


def hover_label(color: str) -> dict[str, Any]:
    """White tooltip with a border in the colour of the mark being hovered."""
    return {
        "bgcolor": "#FFFFFF",
        "bordercolor": color,
        "align": "left",
        "font": {"size": 12, "color": config.INK, "family": config.FONT_FAMILY},
    }


def count_text(value: int) -> str:
    """1234 -> '1,234'."""
    return f"{value:,}"
