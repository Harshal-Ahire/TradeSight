import sqlite3
import pandas as pd
import os
from datetime import date

SQL_DIR = "sql"


def _read_sql(filename: str) -> str:
    path = os.path.join(SQL_DIR, filename)
    with open(path, "r") as f:
        return f.read()


def get_slippage_by_asset(conn: sqlite3.Connection,
                          report_date: str) -> pd.DataFrame:
    sql = _read_sql("slippage_by_asset.sql")
    df = pd.read_sql_query(sql, conn, params={"report_date": report_date})
    return df


def get_tca_summary(conn: sqlite3.Connection,
                    report_date: str) -> pd.DataFrame:
    sql = _read_sql("tca_summary.sql")
    df = pd.read_sql_query(sql, conn, params={"report_date": report_date})
    return df


def get_daily_volume(conn: sqlite3.Connection,
                     report_date: str) -> pd.DataFrame:
    sql = _read_sql("daily_volume.sql")
    df = pd.read_sql_query(sql, conn, params={"report_date": report_date})
    return df


def get_all_trades_for_date(conn: sqlite3.Connection,
                             report_date: str) -> pd.DataFrame:
    """Pull full trade-level detail for a given date — used by anomaly detection."""
    sql = """
        SELECT
            trade_id,
            ticker,
            asset_class,
            side,
            quantity,
            exec_price,
            arrival_price,
            commission,
            notional_value,
            (exec_price - arrival_price) / arrival_price * 10000  AS slippage_bps,
            commission + ABS(exec_price - arrival_price) * quantity AS total_cost
        FROM trades
        WHERE trade_date = :report_date
    """
    df = pd.read_sql_query(sql, conn, params={"report_date": report_date})
    return df


def get_available_dates(conn: sqlite3.Connection) -> list:
    rows = conn.execute(
        "SELECT DISTINCT trade_date FROM trades ORDER BY trade_date"
    ).fetchall()
    return [r[0] for r in rows]