"""Recommendation panel at the top of the page: what to do. Fixed text, it does not follow the filters."""
from __future__ import annotations

from .. import config, ui


def render() -> None:
    ui.html(ui.recommendation_html(config.RECOMMENDATIONS, config.RECOMMENDATION_TAG_LABEL, config.NEXT_STEP))
