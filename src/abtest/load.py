"""Load the cleaned DataFrame into SQLite and run the SQL queries."""
from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd


def build_database(df: pd.DataFrame, db_path: Path, schema_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()
    with closing(sqlite3.connect(db_path)) as conn:
        conn.executescript(schema_path.read_text())
        df.to_sql("ab_users", conn, if_exists="append", index=False, chunksize=50_000)
        conn.commit()


def run_queries(db_path: Path, queries_dir: Path, tables_dir: Path) -> dict[str, pd.DataFrame]:
    """Run every sql/queries/q*.sql in filename order; save each result as a CSV."""
    tables_dir.mkdir(parents=True, exist_ok=True)
    results: dict[str, pd.DataFrame] = {}
    with closing(sqlite3.connect(db_path)) as conn:
        for sql_file in sorted(queries_dir.glob("q*.sql")):
            result = pd.read_sql_query(sql_file.read_text(), conn)
            result.to_csv(tables_dir / f"{sql_file.stem}.csv", index=False)
            results[sql_file.stem] = result
    return results
