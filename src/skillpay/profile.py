"""Write results/source_log.csv: rows, columns and date range of each source file."""
from __future__ import annotations

import pandas as pd

from .build import connect
from .models import save
from .paths import ROOT

# file name prefix -> SQL for the period covered
PERIOD = {
    "data_jobs": "min(job_posted_date), max(job_posted_date)",
    "indeed_": "min(date), max(date)",
    "worldbank_": "min(period), max(period)",
    "eurostat_": "min(TIME_PERIOD), max(TIME_PERIOD)",
}


def main() -> None:
    con, rows = connect(), []
    for f in pd.read_csv(ROOT / "data" / "manifest.csv").itertuples():
        path = (ROOT / f.folder / f.file).as_posix()
        source = (f"read_csv('{path}', header = true, all_varchar = true, quote = '\"', escape = '\"', "
                  "max_line_size = 20000000, strict_mode = false)")
        columns = [c[0] for c in con.execute(f"DESCRIBE SELECT * FROM {source}").fetchall()]
        count = con.execute(f"SELECT count(*) FROM {source}").fetchall()[0][0]
        period = next((v for k, v in PERIOD.items() if f.file.startswith(k)), None)
        if period:
            first, last = con.execute(f"SELECT {period} FROM {source}").fetchall()[0]
        else:
            first = last = "".join(c for c in f.file if c.isdigit())
        rows.append({"file": f.file, "rows": count, "columns": len(columns), "first": first, "last": last, "licence": f.licence})
        print(rows[-1], flush=True)
    save(pd.DataFrame(rows), "source_log")


if __name__ == "__main__":
    main()
