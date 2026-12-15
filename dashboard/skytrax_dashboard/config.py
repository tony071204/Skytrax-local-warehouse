"""Central settings for the dashboard.

Every name, colour, label and piece of fixed wording lives here, so the rest of the code has no
magic strings. This module contains no logic and never touches the data.
"""
from __future__ import annotations

import os
from pathlib import Path

# ---------------------------------------------------------------------------------------------
# Data source
# ---------------------------------------------------------------------------------------------
# DuckDB file written by dbt. Set the SKYTRAX_DB environment variable to point somewhere else.
DB_PATH = Path(
    os.environ.get(
        "SKYTRAX_DB",
        Path(__file__).resolve().parents[2] / "database" / "dev.duckdb",
    )
)
DB_SCHEMA = "main"

# Reporting tables built by dbt (skytrax/models/reporting). They hold COUNTS at the finest grain the
# sidebar filters need; the dashboard adds up the rows that pass the filters and then divides.
TABLE_RECOMMEND_CUBE = "rpt_recommend_cube"
TABLE_SERVICE_CUBE = "rpt_service_cube"
TABLE_DRIVER_CUBE = "rpt_driver_cube"
TABLE_AIRLINE_GROUPS = "rpt_airline_groups"

# ---------------------------------------------------------------------------------------------
# Rules that decide what may be drawn
# ---------------------------------------------------------------------------------------------
MIN_REVIEWS = 20          # a figure is drawn only when it rests on 20 or more reviews
SIGNIFICANT_Z = 2.0       # a difference counts as real only above this many standard errors

# The two windows of "Has British Airways recovered from Covid?" (flown years, both ends included).
PRE_YEARS = (2016, 2019)
POST_FIRST_YEAR = 2023

# Cabins with enough reviews for the driver analysis (section 5).
DRIVER_CABINS = ("Economy Class", "Business Class")

# ---------------------------------------------------------------------------------------------
# Comparison groups (values of `comparison_group` in the reporting tables)
# ---------------------------------------------------------------------------------------------
BA = "British Airways"
PEERS = "European peers"
LEADERS = "Global leaders"

# Names shown to the reader.
GROUP_LABEL = {
    BA: "British Airways",
    PEERS: "European Rival Airlines",
    LEADERS: "Global Leader Airlines",
}
# Order of the group bars: highest recommend rate first.
GROUP_BAR_ORDER = (LEADERS, PEERS, BA)

# ---------------------------------------------------------------------------------------------
# Service areas (values of `service_area` in the reporting tables)
# ---------------------------------------------------------------------------------------------
CORE_SERVICES = (
    "ground_service",
    "cabin_staff_service",
    "seat_comfort",
    "food_and_beverages",
    "wifi_and_connectivity",
    "inflight_entertainment",
)
SERVICE_LABEL = {
    "ground_service": "Ground service",
    "cabin_staff_service": "Cabin staff",
    "seat_comfort": "Seat comfort",
    "food_and_beverages": "Food & beverages",
    "wifi_and_connectivity": "Wi-Fi",
    "inflight_entertainment": "Inflight entertainment",
}
# Same labels split over two lines, for the narrow columns of vertical bar charts.
SERVICE_LABEL_WRAPPED = {
    "ground_service": "Ground<br>service",
    "cabin_staff_service": "Cabin<br>staff",
    "seat_comfort": "Seat<br>comfort",
    "food_and_beverages": "Food &<br>beverages",
    "wifi_and_connectivity": "Wi-Fi",
    "inflight_entertainment": "Inflight<br>entertainment",
}

# ---------------------------------------------------------------------------------------------
# Cabins: value of `cabin_name` -> label shown to the reader
# ---------------------------------------------------------------------------------------------
CABIN_LABEL = {
    "Economy Class": "Economy",
    "Premium Economy": "Premium Economy",
    "Business Class": "Business",
    "First Class": "First Class",
}
# Order of the bars on the cabin chart (top to bottom).
CABIN_BAR_ORDER = ("First Class", "Business Class", "Premium Economy", "Economy Class")
# Options of the sidebar cabin filter.
ALL_CABINS = "All cabins"
CABIN_FILTER_OPTIONS = (ALL_CABINS, "Economy", "Business", "Premium Economy", "First Class")
CABIN_FROM_LABEL = {label: name for name, label in CABIN_LABEL.items()}

# ---------------------------------------------------------------------------------------------
# Colours
# ---------------------------------------------------------------------------------------------
NAVY = "#01295C"
BLUE = "#075AAA"
RED = "#EB2226"
TEAL = "#2A9D8F"
AMBER = "#E0A030"
LIGHT_BLUE = "#9DB8D6"

INK = "#111827"             # tick labels and values
TEXT_SECONDARY = "#374151"  # axis titles, legends
TEXT_MUTED = "#6B7280"
AXIS_LINE = "#9CA3AF"

GROUP_COLOR = {BA: BLUE, PEERS: AMBER, LEADERS: TEAL}

# ---------------------------------------------------------------------------------------------
# Typography and chart sizes
# ---------------------------------------------------------------------------------------------
FONT_FAMILY = 'Inter, "Segoe UI", Arial, sans-serif'

CHART_HEIGHT = {
    "group_bars": 260,
    "trend": 400,
    "dumbbell": 500,
    "cabin": 400,
    "service_gap": 420,
    "heatmap": 420,
    "sparkline": 92,
    "dialog_services": 250,
}

# ---------------------------------------------------------------------------------------------
# Wording that is fixed text, not computed from the data
# ---------------------------------------------------------------------------------------------
APP_TITLE = "British Airways Service Gap Analysis"
SLOGAN = "To Fly. To Serve."
RATE_LABEL = "% of reviews that recommend"

SECTION_OVERVIEW = "Recommendation Overview"
SECTION_COVID = "Has British Airways Recovered from Covid?"
SECTION_CABINS = "Which Cabins Fall Short?"
SECTION_SERVICES = "Which Services Fall Short?"
SECTION_DRIVERS = "What Makes Passengers Say Yes?"

TITLE_RATE_BARS = "% of reviews that recommend"
TITLE_REVIEW_BARS = "Number of reviews"
TITLE_TREND = "% of reviews that recommend, by year flown"
TITLE_DUMBBELL = "Average rating by service area"
TITLE_CABINS = "% of reviews that recommend, by cabin"
TITLE_SERVICES = "Average rating by service area"
TITLE_DRIVERS = "% of reviews that recommend, by service rating"

# Time bands on the British Airways trend chart: (label, first x, last x, colour, opacity).
# Boundaries sit half a year outside the years they cover so the bands touch each other.
TREND_BANDS = (
    ("2016-2019", 2015.5, 2019.5, BLUE, 0.12),
    ("Covid", 2019.5, 2022.5, "#F59E0B", 0.22),
    ("2023-2026", 2022.5, 2026.5, BLUE, 0.12),
)
TREND_BAND_LABEL_COLOR = {"2016-2019": BLUE, "Covid": "#B45309", "2023-2026": BLUE}

# Recommendation panel: (action tag, headline, optional short reason). Strategy is a judgement
# written by hand, it is not computed from the reviews.
RECOMMENDATIONS = (
    ("fund", "Ground service, Economy Class first, then Business Class", None),
    ("fund", "Then Economy Class seat comfort, cabin staff and food & beverages", None),
    ("hold", "Wi-Fi and inflight entertainment", "Largest rating gaps, but little effect on recommending."),
    ("keep", "Business Class as it is, apart from ground service", None),
    ("reopen", "Premium Economy and First Class", "When each has 20+ recent reviews."),
)
RECOMMENDATION_TAG_LABEL = {"fund": "Fund", "hold": "Hold", "keep": "Keep", "reopen": "Reopen"}
NEXT_STEP = (
    "Improve ground service, including check-in, baggage and transfers, "
    "and encourage more passengers to leave reviews."
)
