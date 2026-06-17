-- volume split by asset class and side
-- useful for seeing if one desk is dominating flow on a given day

SELECT
    trade_date,
    asset_class,
    side,
    COUNT(*)                        AS trade_count,
    ROUND(SUM(quantity), 2)         AS total_quantity,
    ROUND(SUM(notional_value), 2)   AS total_notional_value,
    ROUND(AVG(notional_value), 2)   AS avg_trade_size
FROM trades
WHERE trade_date = :report_date
GROUP BY trade_date, asset_class, side
ORDER BY total_notional_value DESC;