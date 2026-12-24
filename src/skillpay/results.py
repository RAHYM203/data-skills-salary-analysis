"""Read and write the tables in results/."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .paths import RESULTS


def read(name: str) -> pd.DataFrame:
    return pd.read_csv(RESULTS / f"{name}.csv")


def save(frame: pd.DataFrame, name: str) -> pd.DataFrame:
    if np.isinf(frame.select_dtypes("number").to_numpy(float)).any():
        raise ValueError(f"{name} contains an infinite value")
    RESULTS.mkdir(exist_ok=True)
    frame.to_csv(RESULTS / f"{name}.csv", index=False, float_format="%.5g", lineterminator="\n")
    return frame
