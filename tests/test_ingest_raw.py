import duckdb
import pytest

from scripts.ingest_raw import CSV_FILES, main


def create_test_csvs(folder):
    """Create fake csvs to test"""
    for name in CSV_FILES:
        (folder / name).write_text("id,name\n1,a\n2,b\n")

def test_missing_csv_raises_error(tmp_path):
    db_path = tmp_path / "test.duckdb"

    with pytest.raises(FileNotFoundError):
        main(data_dir=tmp_path, db_path=db_path)

def test_creates_all_raw_tables(tmp_path):
    create_test_csvs(tmp_path)
    db_path = tmp_path / "test.duckdb"

    main(data_dir=tmp_path, db_path=db_path)

    con = duckdb.connect(str(db_path))
    tables = {row[0] for row in con.execute("SHOW TABLES").fetchall()}
    con.close()

    expected = {"raw_" + name.replace(".csv", "") for name in CSV_FILES}
    assert tables == expected

def test_row_counts_match_csv(tmp_path):
    create_test_csvs(tmp_path)
    db_path = tmp_path / "test.duckdb"

    main(data_dir=tmp_path, db_path=db_path)

    con = duckdb.connect(str(db_path))
    for name in CSV_FILES:
        table = "raw_" + name.replace(".csv", "")
        n = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        assert n == 2
    con.close()

def test_running_twice_does_not_duplicate_rows(tmp_path):
    create_test_csvs(tmp_path)
    db_path = tmp_path / "test.duckdb"

    main(data_dir=tmp_path, db_path=db_path)
    main(data_dir=tmp_path, db_path=db_path)

    con = duckdb.connect(str(db_path))
    n = con.execute("SELECT COUNT(*) FROM raw_airlines").fetchone()[0]
    con.close()
    assert n == 2


def counts(db_path):
    con = duckdb.connect(str(db_path))
    out = {}
    for name in CSV_FILES:
        table = "raw_" + name.replace(".csv", "")
        out[table] = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
    con.close()
    return out


def test_failed_refresh_keeps_every_table_at_baseline(tmp_path):
    """Change the first CSV, remove the last, rerun: all six tables stay at the baseline."""
    create_test_csvs(tmp_path)
    db_path = tmp_path / "test.duckdb"
    main(data_dir=tmp_path, db_path=db_path)
    baseline = counts(db_path)

    (tmp_path / CSV_FILES[0]).write_text("id,name\n1,a\n2,b\n3,c\n4,d\n")
    (tmp_path / CSV_FILES[-1]).unlink()
    with pytest.raises(FileNotFoundError):
        main(data_dir=tmp_path, db_path=db_path)

    assert counts(db_path) == baseline


def test_retry_refreshes_all_tables_together(tmp_path):
    """After the failure above, restoring the last CSV and rerunning refreshes all six."""
    create_test_csvs(tmp_path)
    db_path = tmp_path / "test.duckdb"
    main(data_dir=tmp_path, db_path=db_path)

    (tmp_path / CSV_FILES[0]).write_text("id,name\n1,a\n2,b\n3,c\n4,d\n")
    (tmp_path / CSV_FILES[-1]).unlink()
    with pytest.raises(FileNotFoundError):
        main(data_dir=tmp_path, db_path=db_path)
    (tmp_path / CSV_FILES[-1]).write_text("id,name\n1,a\n2,b\n")
    main(data_dir=tmp_path, db_path=db_path)

    after = counts(db_path)
    assert after["raw_" + CSV_FILES[0].replace(".csv", "")] == 4
    assert all(n >= 2 for n in after.values())


def test_error_inside_transaction_rolls_back_all_tables(tmp_path):
    """A CSV that exists but cannot be read must not leave the earlier tables refreshed."""
    create_test_csvs(tmp_path)
    db_path = tmp_path / "test.duckdb"
    main(data_dir=tmp_path, db_path=db_path)
    baseline = counts(db_path)

    (tmp_path / CSV_FILES[0]).write_text("id,name\n1,a\n2,b\n3,c\n4,d\n")
    (tmp_path / CSV_FILES[-1]).unlink()
    (tmp_path / CSV_FILES[-1]).mkdir()  # exists, but DuckDB cannot read a folder as a CSV
    with pytest.raises(Exception):
        main(data_dir=tmp_path, db_path=db_path)

    assert counts(db_path) == baseline
