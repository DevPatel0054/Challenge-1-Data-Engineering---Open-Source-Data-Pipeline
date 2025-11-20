# covid_pipeline/transform.py
from __future__ import annotations

import pandas as pd


EXPECTED_COLUMNS = [
    "Country/Region",
    "Confirmed",
    "Deaths",
    "Recovered",
    "Active",
]


def _ensure_expected_columns(df: pd.DataFrame) -> None:
    missing = [c for c in EXPECTED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Dataset missing required columns: {missing}")


def clean_covid_data(raw_df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and normalize the raw COVID dataset into a simple country-level schema.

    Output columns:
        country, confirmed, deaths, recovered, active
    """
    _ensure_expected_columns(raw_df)

    df = raw_df.copy()

    # Keep only the columns we care about
    df = df[EXPECTED_COLUMNS]

    # Rename columns
    df = df.rename(
        columns={
            "Country/Region": "country",
            "Confirmed": "confirmed",
            "Deaths": "deaths",
            "Recovered": "recovered",
            "Active": "active",
        }
    )

    # Strip whitespace and drop rows without a country
    df["country"] = df["country"].astype(str).str.strip()
    df = df[df["country"].notna() & (df["country"] != "")]

    # Ensure numeric types, convert errors to 0
    numeric_cols = ["confirmed", "deaths", "recovered", "active"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).astype("int64")

    # Deduplicate by country — keep highest confirmed
    df = (
        df.sort_values(["country", "confirmed"], ascending=[True, False])
        .drop_duplicates(subset=["country"], keep="first")
    )

    # Remove meaningless rows (confirmed == 0)
    df = df[df["confirmed"] > 0]

    df = df.reset_index(drop=True)
    return df
