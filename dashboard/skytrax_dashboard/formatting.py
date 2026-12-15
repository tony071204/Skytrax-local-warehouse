"""Number formatting shared by charts and headlines."""
from __future__ import annotations

MINUS = "−"  # a real minus sign, not a hyphen


def signed(value: float, decimals: int = 2) -> str:
    """+1.55 or −0.54: always show the sign."""
    sign = "+" if value > 0 else MINUS if value < 0 else ""
    return f"{sign}{abs(value):.{decimals}f}"


def gap_percent(value: float) -> str:
    """A gap in points written as −33% (no decimals from 10 up, one decimal below)."""
    decimals = 0 if abs(value) >= 10 else 1
    return f"{MINUS if value < 0 else ''}{abs(value):.{decimals}f}%"
