"""Ingest the Skytrax raw CSVs into the local DuckDB warehouse.

Reads the CSVs in `data/` and writes each one as a raw_* table
inside `database/dev.duckdb`.

Usage:
    python scripts/ingest_raw.py
"""

from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DB_PATH = ROOT / "database" / "dev.duckdb"

CSV_FILES = [
    "airlines.csv",
    "airports.csv",
    "airline_reviews.csv",
    "airport_reviews.csv",
    "lounge_reviews.csv",
    "seat_reviews.csv",
]


def main(data_dir: Path = DATA_DIR, db_path: Path = DB_PATH) -> None:
    # Check every input first: a missing CSV must stop the run before any table is touched.
    paths = [data_dir / csv for csv in CSV_FILES]
    missing = [str(path) for path in paths if not path.exists()]
    if missing:
        raise FileNotFoundError("Missing CSV: " + ", ".join(missing))

    con = duckdb.connect(str(db_path))
    try:
        print(f"Ingesting into {db_path}")
        # One transaction for all six tables: they are refreshed together or not at all.
        con.execute("BEGIN TRANSACTION")
        try:
            for path in paths:
                table = f"raw_{path.stem}"  # airlines.csv -> raw_airlines
                con.execute(
                    f"CREATE OR REPLACE TABLE {table} AS "
                    f"SELECT * FROM read_csv_auto(?, sample_size=-1)",
                    [str(path)],
                )
                n = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                print(f"  {table}: {n} rows")
            con.execute("COMMIT")
        except Exception:
            con.execute("ROLLBACK")
            raise
    finally:
        con.close()
    print("Done.")


if __name__ == "__main__":
    main()