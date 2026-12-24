"""Rebuild everything, from download to dashboard: python run_all.py"""
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEPS = [
    ["-m", "skillpay.download"], ["-m", "skillpay.build"],
    ["-m", "pytest", "-q", "tests/test_mapping.py", "tests/test_tables.py", "tests/test_conversion.py"],
    ["-m", "skillpay.models"], ["-m", "skillpay.forecast"], ["-m", "skillpay.decide"], ["-m", "skillpay.figures"],
    ["-m", "skillpay.render"], ["-m", "skillpay.dashboard"],
    ["-m", "pytest", "-q", "tests/test_statistics.py", "tests/test_documents.py", "tests/test_conclusions.py",
     "tests/test_sql_on_sample.py", "tests/test_recalculation.py"],
]


def main() -> None:
    environment = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    for step in STEPS:
        start = time.time()
        print(f"\n== {' '.join(step[1:])}", flush=True)
        subprocess.run([sys.executable, *step], cwd=ROOT, env=environment, check=True)
        print(f"   finished in {time.time() - start:.0f}s", flush=True)
    print("\nDone. Open docs/index.html for the dashboard.")


if __name__ == "__main__":
    main()
