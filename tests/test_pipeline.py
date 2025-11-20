# tests/test_pipeline.py
from __future__ import annotations

import os
import sqlite3
import tempfile

import pandas as pd
import pytest

from covid_pipeline.transform import clean_covid_data
from db import save_to_sqlite, query_top_n, global_summary
from download_data import fetch_data


def _sample_raw_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Country/Region": ["Aland", "Aland", "Nowhere"],
            "Confirmed": [100, 90, 0],
            "Deaths": [5, 4, 0],
            "Recovered": [80, 70, 0],
            "Active": [15, 16, 0],
        }
    )


def test_clean_covid_data_basic_normalization():
    raw = _sample_raw_df()
    cleaned = clean_covid_data(raw)

    # Only one row for "Aland", max confirmed should be 100
    assert len(cleaned) == 1
    row = cleaned.iloc[0]
    assert row["country"] == "Aland"
    assert row["confirmed"] == 100
    assert row["deaths"] == 5
    assert row["recovered"] == 80
    assert row["active"] == 15


def test_clean_covid_data_filters_zero_confirmed():
    raw = _sample_raw_df()
    cleaned = clean_covid_data(raw)
    assert "Nowhere" not in cleaned["country"].values


def test_save_to_sqlite_and_query_top_n(tmp_path):
    db_path = tmp_path / "test.db"
    df = clean_covid_data(_sample_raw_df())

    save_to_sqlite(df, db_path=str(db_path))

    results = query_top_n("confirmed", n=5, db_path=str(db_path))
    assert len(results) == 1
    assert results[0][0] == "Aland"  # country
    assert results[0][1] == 100      # confirmed


def test_query_top_n_invalid_metric_raises(tmp_path):
    db_path = tmp_path / "test.db"
    df = clean_covid_data(_sample_raw_df())
    save_to_sqlite(df, db_path=str(db_path))

    with pytest.raises(ValueError):
        query_top_n("not_a_metric", n=5, db_path=str(db_path))


def test_global_summary(tmp_path):
    db_path = tmp_path / "test.db"
    df = clean_covid_data(_sample_raw_df())
    save_to_sqlite(df, db_path=str(db_path))

    confirmed, deaths, recovered, active = global_summary(db_path=str(db_path))
    assert confirmed == 100
    assert deaths == 5
    assert recovered == 80
    assert active == 15


def test_fetch_data_nonexistent_local_file_raises(tmp_path):
    fake_path = tmp_path / "missing.csv"
    with pytest.raises(FileNotFoundError):
        fetch_data(fake_path)
