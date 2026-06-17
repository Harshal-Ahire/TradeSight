import random
import uuid
import csv
from datetime import date, timedelta

# not trying to be perfectly realistic here, just enough that the
# slippage distributions look plausible and the anomalies stand out

ASSET_CLASSES = ["equity", "fx", "fixed_income", "commodity"]
TICKERS = {
    "equity":       ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "JPM", "BAC", "GS"],
    "fx":           ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD"],
    "fixed_income": ["US10Y", "US2Y", "BUND10Y", "JGB10Y"],
    "commodity":    ["GOLD", "SILVER", "WTI", "BRENT", "NATGAS"],
}
BROKERS = ["Goldman", "Morgan Stanley", "Barclays", "Citi", "JPMorgan", "UBS"]
SIDES = ["BUY", "SELL"]


def generate_trade(trade_date: date, inject_anomaly: bool = False) -> dict:
    asset_class = random.choice(ASSET_CLASSES)
    ticker = random.choice(TICKERS[asset_class])
    side = random.choice(SIDES)

    arrival_price = round(random.uniform(10, 500), 4)

    if inject_anomaly:
        # anomalies: wild slippage or huge trade sizes
        anomaly_type = random.choice(["slippage", "size"])
        if anomaly_type == "slippage":
            # massive adverse slippage
            slippage_pct = random.uniform(0.03, 0.08)
            sign = 1 if side == "BUY" else -1
            exec_price = round(arrival_price * (1 + sign * slippage_pct), 4)
            quantity = round(random.uniform(100, 2000), 2)
        else:
            # enormous trade size
            exec_price = round(arrival_price * (1 + random.uniform(-0.001, 0.001)), 4)
            quantity = round(random.uniform(50000, 200000), 2)
    else:
        # normal trades: small slippage, reasonable size
        slippage_pct = random.uniform(-0.002, 0.002)
        exec_price = round(arrival_price * (1 + slippage_pct), 4)
        quantity = round(random.uniform(100, 5000), 2)

    notional_value = round(exec_price * quantity, 2)
    commission = round(notional_value * random.uniform(0.0001, 0.0005), 4)

    return {
        "trade_id":      str(uuid.uuid4()),
        "trade_date":    trade_date.isoformat(),
        "asset_class":   asset_class,
        "ticker":        ticker,
        "side":          side,
        "quantity":      quantity,
        "exec_price":    exec_price,
        "arrival_price": arrival_price,
        "commission":    commission,
        "notional_value": notional_value,
        "broker":        random.choice(BROKERS),
    }


def generate_dataset(num_records: int = 10000, anomaly_rate: float = 0.05,
                     output_path: str = "data/mock_trades.csv") -> None:
    start_date = date(2024, 1, 1)
    end_date = date(2024, 12, 31)
    date_range = [start_date + timedelta(days=i)
                  for i in range((end_date - start_date).days + 1)]
    # skip weekends roughly
    date_range = [d for d in date_range if d.weekday() < 5]

    records = []
    num_anomalies = int(num_records * anomaly_rate)

    for i in range(num_records):
        trade_date = random.choice(date_range)
        is_anomaly = i < num_anomalies
        records.append(generate_trade(trade_date, inject_anomaly=is_anomaly))

    # shuffle so anomalies aren't all at the top
    random.shuffle(records)

    fieldnames = list(records[0].keys())
    with open(output_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)

    print(f"Generated {num_records} trades ({num_anomalies} anomalies) → {output_path}")


if __name__ == "__main__":
    generate_dataset()