-- total transaction cost = commission + slippage cost in dollar terms
-- slippage cost = abs(exec_price - arrival_price) * quantity

SELECT
    trade_date,
    asset_class,
    COUNT(*)                                                AS num_trades,
    ROUND(SUM(commission), 2)                               AS total_commission,
    ROUND(SUM(ABS(exec_price - arrival_price) * quantity), 2) AS total_slippage_cost,
    ROUND(
        SUM(commission) + SUM(ABS(exec_price - arrival_price) * quantity),
        2
    )                                                       AS total_tca_cost,
    ROUND(SUM(notional_value), 2)                           AS total_notional
FROM trades
WHERE trade_date = :report_date
GROUP BY trade_date, asset_class
ORDER BY total_tca_cost DESC;