"""Page header: the title, centred."""
from __future__ import annotations

from html import escape

from .. import config, ui


def render() -> None:
    ui.html(f'<div class="app-header"><h1>{escape(config.APP_TITLE)}</h1></div>')
