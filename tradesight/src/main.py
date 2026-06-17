"""
main.py — entry point for TradeSight pipeline

Run this to:
  1. Generate mock trade data (if not already present)
  2. Ingest into SQLite
  3. Run TCA SQL queries for the most recent available date
  4. Detect anomalies using Isolation Forest
  5. Export Excel report

Usage:
    python src/main.py
    python src/main.py --date 2024-06-15
    python src/main.py --all-dates   # runs report for every date in DB
"""

import argparse
import os
import sys
from datetime import date

# make sure imports work when running from project root
sys.path.insert(0, os.path.dirname(__file__))

from generate_mock_data import generate_dataset
from ingest import ingest_all
from tca_queries import (
    get_tca_summary,
    get_slippage_by_asset,
    get_daily_volume,
    get_all_trades_for_date,
    get_available_dates,
)
from anomaly_detection import detect_anomalies, get_flagged_trades
from report_builder import build_report


def run_for_date(conn, report_date: str) -> None:
    print(f"\n--- Running pipeline for {report_date} ---")

    tca_df      = get_tca_summary(conn, report_date)
    slippage_df = get_slippage_by_asset(conn, report_date)
    volume_df   = get_daily_volume(conn, report_date)
    trades_df   = get_all_trades_for_date(conn, report_date)

    if trades_df.empty:
        print(f"No trades found for {report_date}, skipping.")
        return

    trades_with_flags = detect_anomalies(trades_df)
    flagged_df = get_flagged_trades(trades_with_flags)

    build_report(
        tca_summary_df=tca_df,
        slippage_df=slippage_df,
        volume_df=volume_df,
        anomalies_df=flagged_df,
        report_date=report_date,
    )


def main():
    parser = argparse.ArgumentParser(description="TradeSight TCA Pipeline")
    parser.add_argument("--date",       type=str, help="Run for a specific date (YYYY-MM-DD)")
    parser.add_argument("--all-dates",  action="store_true", help="Run for all dates in the DB")
    parser.add_argument("--skip-gen",   action="store_true", help="Skip mock data generation")
    args = parser.parse_args()

    # step 1: generate data if needed
    if not args.skip_gen and not os.path.exists("data/mock_trades.csv"):
        print("Generating mock trade data...")
        os.makedirs("data", exist_ok=True)
        generate_dataset(num_records=10000, anomaly_rate=0.05)

    # step 2: ingest
    conn = ingest_all()

    # step 3: determine which dates to run
    if args.all_dates:
        dates = get_available_dates(conn)
        print(f"Running for {len(dates)} dates...")
    elif args.date:
        dates = [args.date]
    else:
        # default: most recent date in the DB
        dates = get_available_dates(conn)
        if not dates:
            print("No trade data found in DB. Exiting.")
            return
        dates = [dates[-1]]
        print(f"No date specified. Defaulting to most recent: {dates[0]}")

    for d in dates:
        run_for_date(conn, d)

    conn.close()
    print("\nDone.")


if __name__ == "__main__":
    main()