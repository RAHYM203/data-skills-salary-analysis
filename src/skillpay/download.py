"""Download the source files and record them in data/manifest.csv.

Survey, job ads and Indeed files are pinned to a commit and saved in data/raw/ (not in git).
World Bank and Eurostat revise their data and cannot be pinned, so the extract used here is
kept in data/snapshots/ and only fetched again with --refresh.

Usage: python -m skillpay.download [--refresh]
"""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

from .paths import MANIFEST, RAW, SNAPSHOTS

SURVEY_COMMIT = "9dd5c163b7ec09ce5503f711c37a99dbd80ff3c7"
INDEED_COMMIT = "783e77fd9dde68e3144043dbc051fd327e05fe4c"
INDEED_COMMIT_2025 = "0d1fe72305861ade59149840ca2a078dc56e6061"  # 16 Dec 2025, to measure revisions
JOBS_REVISION = "ed776e5a0a8c40ea9d5efbd800772ae52e140f3e"

SURVEY_BASE = f"https://media.githubusercontent.com/media/StackExchange/Survey/{SURVEY_COMMIT}/packages/archive"
INDEED_BASE = f"https://raw.githubusercontent.com/hiring-lab/job_postings_tracker/{INDEED_COMMIT}"
EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data"
WORLD_BANK = "https://api.worldbank.org/v2/country/all/indicator"

ODBL = "ODbL 1.0"
CCBY = "CC BY 4.0"
INDEED_COUNTRIES = ["US", "GB", "DE", "CA", "AU", "FR"]

PINNED = {
    **{f"survey_{y}.csv": (f"{SURVEY_BASE}/{y}/results.csv", ODBL) for y in (2023, 2024, 2025)},
    "survey_2026.csv": (f"{SURVEY_BASE}/2026/survey_results_public.csv", ODBL),
    **{f"survey_schema_{y}.csv": (f"{SURVEY_BASE}/{y}/schema.csv", ODBL) for y in (2023, 2024, 2025)},
    "survey_schema_2026.csv": (f"{SURVEY_BASE}/2026/survey_results_schema.csv", ODBL),
    "data_jobs.csv": (
        f"https://huggingface.co/datasets/lukebarousse/data_jobs/resolve/{JOBS_REVISION}/data_jobs.csv",
        "Apache-2.0",
    ),
    **{
        f"indeed_sector_{c}.csv": (f"{INDEED_BASE}/{c}/job_postings_by_sector_{c}.csv", CCBY)
        for c in INDEED_COUNTRIES
    },
    **{
        f"indeed_vintage2025_{c}.csv": (
            f"https://raw.githubusercontent.com/hiring-lab/job_postings_tracker/{INDEED_COMMIT_2025}"
            f"/{c}/job_postings_by_sector_{c}.csv", CCBY)
        for c in INDEED_COUNTRIES if c != "FR"
    },
}

API = {
    "worldbank_ppp.csv": (
        f"{WORLD_BANK}/PA.NUS.PRVT.PP?format=json&date=2022:2026&per_page=20000", CCBY),
    "worldbank_cpi_monthly.csv": (
        f"{WORLD_BANK}/CPTOTSAXN?source=15&format=json&date=2023M01:2026M11&per_page=20000", CCBY),
    "eurostat_oja1.csv": (f"{EUROSTAT}/isoc_sk_oja1/?format=SDMX-CSV", CCBY),
    "eurostat_oja2.csv": (f"{EUROSTAT}/isoc_sk_oja2/?format=SDMX-CSV", CCBY),
    "eurostat_ses22_annual.csv": (f"{EUROSTAT}/earn_ses22_28/?format=SDMX-CSV", CCBY),
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def read_manifest() -> dict[str, dict]:
    if not MANIFEST.exists():
        return {}
    with open(MANIFEST, newline="", encoding="utf-8") as handle:
        return {row["file"]: row for row in csv.DictReader(handle)}


def fetch(url: str, target: Path) -> None:
    temporary = target.with_suffix(".part")
    with requests.get(url, stream=True, timeout=300) as response:
        response.raise_for_status()
        with open(temporary, "wb") as handle:
            for block in response.iter_content(1 << 20):
                handle.write(block)
    temporary.rename(target)


def get_pinned(name: str, old: dict[str, dict]) -> dict:
    url, licence = PINNED[name]
    target = RAW / name
    known = old.get(name)
    if not target.exists():
        fetch(url, target)
    date = known["download_date"] if known else dt.date.today().isoformat()
    checksum = sha256(target)
    if known and known["sha256"] != checksum:
        raise SystemExit(f"{name}: checksum differs from data/manifest.csv. Delete the file and retry.")
    return dict(file=name, folder="data/raw", url=url, licence=licence, download_date=date,
                bytes=target.stat().st_size, sha256=checksum)


def extract_api(name: str, content: requests.Response) -> list[list]:
    """Keep only the rows and columns the project uses."""
    if name.startswith("worldbank"):
        rows = [[r["country"]["id"], r["countryiso3code"], r["country"]["value"], r["date"], r["value"]]
                for r in content.json()[1] if r["value"] is not None]
        return [["country_code", "iso3", "country", "period", "value"]] + sorted(rows, key=lambda r: (r[2], r[3]))
    reader = csv.DictReader(io.StringIO(content.text))
    if name == "eurostat_ses22_annual.csv":
        keep = ["sex", "indic_se", "isco08", "age", "sizeclas", "unit", "geo", "TIME_PERIOD", "OBS_VALUE", "OBS_FLAG"]
        rows = [r for r in reader if r["sex"] == "T" and r["age"] == "TOTAL" and r["isco08"] in ("TOTAL", "OC2")]
    elif name == "eurostat_oja2.csv":
        keep = ["isco08", "unit", "geo", "TIME_PERIOD", "OBS_VALUE", "OBS_FLAG"]
        rows = list(reader)
    else:
        keep = ["unit", "geo", "TIME_PERIOD", "OBS_VALUE", "OBS_FLAG"]
        rows = list(reader)
    return [keep] + [[r[k] for k in keep] for r in rows]


def get_api(name: str, old: dict[str, dict], refresh: bool) -> dict:
    url, licence = API[name]
    target = SNAPSHOTS / name
    known = old.get(name)
    if refresh or not target.exists():
        response = requests.get(url, timeout=300)
        response.raise_for_status()
        with open(target, "w", newline="", encoding="utf-8") as handle:
            csv.writer(handle, lineterminator="\n").writerows(extract_api(name, response))
        date = dt.date.today().isoformat()
    else:
        date = known["download_date"] if known else dt.date.today().isoformat()
        if known and known["sha256"] != sha256(target):
            raise SystemExit(f"{name}: the committed snapshot was changed. Restore it or run with --refresh.")
    return dict(file=name, folder="data/snapshots", url=url, licence=licence, download_date=date,
                bytes=target.stat().st_size, sha256=sha256(target))


def main() -> None:
    refresh = "--refresh" in sys.argv
    RAW.mkdir(parents=True, exist_ok=True)
    SNAPSHOTS.mkdir(parents=True, exist_ok=True)
    old = read_manifest()
    rows, failed = [], []
    with ThreadPoolExecutor(max_workers=5) as pool:
        jobs = {n: pool.submit(get_pinned, n, old) for n in PINNED}
        jobs |= {n: pool.submit(get_api, n, old, refresh) for n in API}
        for name, job in jobs.items():
            try:
                rows.append(job.result())
            except requests.RequestException as error:
                url = (PINNED | API)[name][0]
                failed.append(f"{name}: {error}\n  Download by hand: {url}\n  Save as: data/raw/{name}")
    if failed:
        raise SystemExit("Some files could not be downloaded.\n" + "\n".join(failed))
    with open(MANIFEST, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} files present and verified against data/manifest.csv")


if __name__ == "__main__":
    main()
