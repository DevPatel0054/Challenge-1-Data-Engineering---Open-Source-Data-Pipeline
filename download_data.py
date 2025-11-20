# download_data.py
from __future__ import annotations

import pathlib
from typing import Union

import pandas as pd

# CHANGE THIS to a public URL if you have one.
DEFAULT_SOURCE = "data/country_wise_latest.csv"


def fetch_data(source: Union[str, pathlib.Path] = DEFAULT_SOURCE) -> pd.DataFrame:
    """
    Fetch raw COVID country-wise data.

    - If `source` is a URL (starts with http), read via HTTP.
    - Otherwise, treat it as a local CSV path.

    Returns a raw pandas DataFrame.
    """
    source = str(source)
    if source.startswith("http://") or source.startswith("https://"):
        df = pd.read_csv(source)
    else:
        path = pathlib.Path(source)
        if not path.exists():
            raise FileNotFoundError(f"Data source not found: {path}")
        df = pd.read_csv(path)

    if df.empty:
        raise ValueError("Fetched dataset is empty.")

    return df
