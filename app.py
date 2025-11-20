# app.py
from __future__ import annotations

import argparse
from typing import Optional

from download_data import fetch_data
from covid_pipeline.transform import clean_covid_data
from db import (
    DEFAULT_DB_PATH,
    TABLE_NAME,
    save_to_sqlite,
    query_top_n,
    global_summary,
)


def run_etl(source: Optional[str] = None, db_path: str = DEFAULT_DB_PATH) -> None:
    """
    End-to-end ETL:
      1. Fetch raw data
      2. Clean/normalize
      3. Load into SQLite
    """
    if source is None:
        raw_df = fetch_data()
    else:
        raw_df = fetch_data(source)

    cleaned = clean_covid_data(raw_df)
    save_to_sqlite(cleaned, db_path=db_path, table_name=TABLE_NAME)
    print(f"Loaded {len(cleaned)} rows into {db_path}:{TABLE_NAME}")


def cli() -> None:
    parser = argparse.ArgumentParser(
        description="COVID country-wise ETL and query interface."
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # init-db: run full ETL
    init_parser = subparsers.add_parser("init-db", help="Run ETL and load SQLite DB.")
    init_parser.add_argument(
        "--source",
        type=str,
        default=None,
        help="CSV URL or local path (optional; defaults to DEFAULT_SOURCE).",
    )
    init_parser.add_argument(
        "--db-path",
        type=str,
        default=DEFAULT_DB_PATH,
        help="Path to SQLite DB (default: covid.db).",
    )

    # top10: top N countries by metric
    top_parser = subparsers.add_parser(
        "top", help="Show top N countries by a metric."
    )
    top_parser.add_argument(
        "--metric",
        type=str,
        choices=["confirmed", "deaths", "recovered", "active"],
        default="confirmed",
        help="Metric to rank by.",
    )
    top_parser.add_argument(
        "--n",
        type=int,
        default=10,
        help="Number of countries to return.",
    )
    top_parser.add_argument(
        "--db-path",
        type=str,
        default=DEFAULT_DB_PATH,
        help="Path to SQLite DB (default: covid.db).",
    )

    # summary: global totals
    summary_parser = subparsers.add_parser(
        "summary", help="Show global totals across all countries."
    )
    summary_parser.add_argument(
        "--db-path",
        type=str,
        default=DEFAULT_DB_PATH,
        help="Path to SQLite DB (default: covid.db).",
    )

    args = parser.parse_args()

    if args.command == "init-db":
        run_etl(source=args.source, db_path=args.db_path)

    elif args.command == "top":
        rows = query_top_n(metric=args.metric, n=args.n, db_path=args.db_path)
        print(f"Top {args.n} countries by {args.metric}:")
        for country, value in rows:
            print(f"{country:25s} {value:>10d}")

    elif args.command == "summary":
        confirmed, deaths, recovered, active = global_summary(db_path=args.db_path)
        print("Global summary (all countries):")
        print(f"Confirmed: {confirmed}")
        print(f"Deaths   : {deaths}")
        print(f"Recovered: {recovered}")
        print(f"Active   : {active}")


if __name__ == "__main__":
    cli()
