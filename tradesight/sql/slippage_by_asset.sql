-- slippage = (exec_price - arrival_price) / arrival_price * 10000
-- expressed in basis points
-- negative slippage on buys = bad (paid more than expected)

SELECT
    asset_class,
    side,
    COUNT(*)                                                        AS trade_count,
    ROUND(AVG((exec_price - arrival_price) / arrival_price * 10000), 4) AS avg_slippage_bps,
    ROUND(MIN((exec_price - arrival_price) / arrival_price * 10000), 4) AS min_slippage_bps,
    ROUND(MAX((exec_price - arrival_price) / arrival_price * 10000), 4) AS max_slippage_bps
FROM trades
WHERE trade_date = :report_date
GROUP BY asset_class, side
ORDER BY asset_class, side;