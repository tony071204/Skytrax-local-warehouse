"""British Airways Service Gap Analysis: a Streamlit dashboard on top of the dbt reporting layer.

Layers, from data to screen (each one only talks to the layer above it in this list):

    queries/*.sql  the measures: SQL over the rpt_* count cubes
    data.py        runs those queries on DuckDB
    filters.py     the sidebar filters
    metrics.py     maps the filters to query parameters
    charts/        builds Plotly figures from the tables
    sections/      lays out one block of the page (cards, columns, charts)
    ui.py          small HTML pieces shared by the sections (cards, legend, icons)
    config.py      names, colours and wording; no logic
"""
