"""Build the DuckDB database from the files in sql/.

Usage: python -m skillpay.build [first_step]   (03 skips loading the raw files)
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import duckdb

from .paths import DB, MAPPING, RAW, SNAPSHOTS, SQL


def connect(read_only: bool = True) -> duckdb.DuckDBPyConnection:
    return duckdb.connect(str(DB), read_only=read_only)


def run_sql(con: duckdb.DuckDBPyConnection, raw: Path, first: str = "01") -> None:
    for name, folder in (("raw_dir", raw), ("snap_dir", SNAPSHOTS), ("map_dir", MAPPING)):
        con.execute(f"SET VARIABLE {name} = '{folder.as_posix()}'")
    for script in sorted(SQL.glob("*.sql")):
        if script.name < first:
            continue
        start = time.time()
        con.execute(script.read_text(encoding="utf-8"))
        print(f"{script.name:28s} {time.time() - start:5.1f}s")


def main() -> None:
    first = sys.argv[1] if len(sys.argv) > 1 else "01"
    if first == "01":
        DB.unlink(missing_ok=True)
    con = connect(read_only=False)
    run_sql(con, RAW, first)
    con.close()


if __name__ == "__main__":
    main()
