import sqlite3
import csv
import os

DB_PATH = "db/trades.db"
DATA_PATH = "data/mock_trades.csv"
SQL_DIR = "sql"


def get_connection() -> sqlite3.Connection:
    os.makedirs("db", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables(conn: sqlite3.Connection) -> None:
    with open(os.path.join(SQL_DIR, "create_tables.sql"), "r") as f:
        ddl = f.read()
    conn.executescript(ddl)
    conn.commit()
    print("Tables ready.")


def load_csv(conn: sqlite3.Connection, csv_path: str = DATA_PATH) -> int:
    """
    Bulk load from CSV into trades table.
    Uses INSERT OR IGNORE so re-running doesn't blow up on duplicate trade_ids.
    """
    with open(csv_path, "r") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    insert_sql = """
        INSERT OR IGNORE INTO trades
            (trade_id, trade_date, asset_class, ticker, side,
             quantity, exec_price, arrival_price, commission, notional_value, broker)
        VALUES
            (:trade_id, :trade_date, :asset_class, :ticker, :side,
             :quantity, :exec_price, :arrival_price, :commission, :notional_value, :broker)
    """

    # cast numeric fields — CSV reads everything as string
    for row in rows:
        row["quantity"]      = float(row["quantity"])
        row["exec_price"]    = float(row["exec_price"])
        row["arrival_price"] = float(row["arrival_price"])
        row["commission"]    = float(row["commission"])
        row["notional_value"] = float(row["notional_value"])

    conn.executemany(insert_sql, rows)
    conn.commit()

    count = conn.execute("SELECT COUNT(*) FROM trades").fetchone()[0]
    print(f"Loaded. Total trades in DB: {count}")
    return count


def ingest_all() -> sqlite3.Connection:
    conn = get_connection()
    create_tables(conn)
    load_csv(conn)
    return conn


if __name__ == "__main__":
    ingest_all()