# db.py
from __future__ import annotations

import sqlite3
from typing import List, Tuple

import pandas as pd


DEFAULT_DB_PATH = "covid.db"
TABLE_NAME = "covid_stats"


def save_to_sqlite(
    df: pd.DataFrame,
    db_path: str = DEFAULT_DB_PATH,
    table_name: str = TABLE_NAME,
    if_exists: str = "replace",
) -> None:
    """
    Persist the cleaned DataFrame into a SQLite database.
    """
    if df.empty:
        raise ValueError("Cannot save empty DataFrame to database.")

    with sqlite3.connect(db_path) as conn:
        df.to_sql(table_name, conn, if_exists=if_exists, index=False)


def query_top_n(
    metric: str,
    n: int = 10,
    db_path: str = DEFAULT_DB_PATH,
    table_name: str = TABLE_NAME,
) -> List[Tuple]:
    """
    Return top N countries by given metric (confirmed, deaths, recovered, active).
    """
    valid_metrics = {"confirmed", "deaths", "recovered", "active"}
    if metric not in valid_metrics:
        raise ValueError(f"Invalid metric '{metric}'. Must be one of {valid_metrics}.")
    if n <= 0:
        raise ValueError("n must be positive.")

    query = f"""
        SELECT country, {metric}
        FROM {table_name}
        ORDER BY {metric} DESC
        LIMIT ?;
    """

    with sqlite3.connect(db_path) as conn:
        cur = conn.execute(query, (n,))
        rows = cur.fetchall()

    return rows


def global_summary(
    db_path: str = DEFAULT_DB_PATH,
    table_name: str = TABLE_NAME,
) -> Tuple[int, int, int, int]:
    """
    Return total (confirmed, deaths, recovered, active) across all countries.
    """
    query = f"""
        SELECT
            SUM(confirmed),
            SUM(deaths),
            SUM(recovered),
            SUM(active)
        FROM {table_name};
    """

    with sqlite3.connect(db_path) as conn:
        cur = conn.execute(query)
        result = cur.fetchone()

    if result is None:
        raise ValueError("No data found in covid_stats table.")

    return tuple(int(x or 0) for x in result)
