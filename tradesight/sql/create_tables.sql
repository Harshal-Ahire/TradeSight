-- trades table
-- keeping it simple, no foreign keys, this is analytical not transactional

CREATE TABLE IF NOT EXISTS trades (
    trade_id        TEXT PRIMARY KEY,
    trade_date      DATE NOT NULL,
    asset_class     TEXT NOT NULL,        -- equity, fx, fixed_income, commodity
    ticker          TEXT NOT NULL,
    side            TEXT NOT NULL,        -- BUY or SELL
    quantity        REAL NOT NULL,
    exec_price      REAL NOT NULL,        -- price we actually got
    arrival_price   REAL NOT NULL,        -- price when order was sent
    commission      REAL NOT NULL,
    notional_value  REAL NOT NULL,
    broker          TEXT
);

CREATE INDEX IF NOT EXISTS idx_trade_date ON trades(trade_date);
CREATE INDEX IF NOT EXISTS idx_asset_class ON trades(asset_class);