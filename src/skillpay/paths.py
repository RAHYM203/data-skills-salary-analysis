from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
SNAPSHOTS = ROOT / "data" / "snapshots"
MANIFEST = ROOT / "data" / "manifest.csv"
DB = ROOT / "data" / "skillpay.duckdb"
SQL = ROOT / "sql"
MAPPING = ROOT / "mapping"
RESULTS = ROOT / "results"
DOCS = ROOT / "docs"
IMG = DOCS / "img"
FONTS = ROOT / "src" / "skillpay" / "fonts"
