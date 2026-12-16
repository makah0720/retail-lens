
-- =====================================================
-- RETAILLENS: SQL BUSINESS ANALYTICS
-- Author: Makaita Leslie Mugadza
-- =====================================================


-- QUERY 01: Inspect sample transactions

SELECT *
FROM warehouse.fact_sales
ORDER BY row_id
LIMIT 10;


-- QUERY 02: Count total transactions

SELECT
    COUNT(*) AS total_transactions
FROM warehouse.fact_sales;


-- QUERY 03: Executive business KPIs

SELECT
    COUNT(*) AS transaction_lines,
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customers,
    COUNT(DISTINCT product_key) AS total_products,
    ROUND(SUM(sales), 2) AS total_revenue,
    ROUND(SUM(profit), 2) AS total_profit,
    SUM(quantity) AS total_units,

    ROUND(
        SUM(profit) / NULLIF(SUM(sales), 0) * 100,
        2
    ) AS profit_margin_pct,

    ROUND(
        SUM(sales) /
        NULLIF(COUNT(DISTINCT order_id), 0),
        2
    ) AS average_order_value

FROM warehouse.fact_sales;


-- QUERY 04: Transactions generating losses

SELECT
    row_id,
    order_id,
    product_key,
    sales,
    discount,
    profit
FROM warehouse.fact_sales
WHERE profit < 0
ORDER BY profit ASC
LIMIT 20;


-- QUERY 05: Number of loss-making transactions

SELECT
    COUNT(*) AS loss_making_transactions,
    ROUND(SUM(profit), 2) AS combined_net_profit
FROM warehouse.fact_sales
WHERE profit < 0;


-- QUERY 06: Transactions with discounts above 40%

SELECT
    COUNT(*) AS high_discount_transactions,
    ROUND(SUM(sales), 2) AS total_revenue,
    ROUND(SUM(profit), 2) AS total_profit
FROM warehouse.fact_sales
WHERE discount > 0.40;


-- QUERY 07: Performance by exact discount level

SELECT
    ROUND(discount * 100, 2) AS discount_pct,
    COUNT(*) AS transaction_lines,
    ROUND(SUM(sales), 2) AS revenue,
    ROUND(SUM(profit), 2) AS profit,

    ROUND(
        SUM(profit) / NULLIF(SUM(sales), 0) * 100,
        2
    ) AS profit_margin_pct

FROM warehouse.fact_sales

GROUP BY discount
ORDER BY discount;


-- QUERY 08: Product profitability

SELECT
    product_key,
    ROUND(SUM(sales), 2) AS revenue,
    ROUND(SUM(profit), 2) AS profit,
    SUM(quantity) AS units_sold
FROM warehouse.fact_sales

GROUP BY product_key
ORDER BY profit DESC
LIMIT 10;


-- QUERY 09: Identify unprofitable products

SELECT
    product_key,
    ROUND(SUM(sales), 2) AS revenue,
    ROUND(SUM(profit), 2) AS profit
FROM warehouse.fact_sales

GROUP BY product_key

HAVING SUM(profit) < 0

ORDER BY profit ASC;


-- QUERY 10: Customer purchase behaviour

SELECT
    customer_id,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(sales), 2) AS total_spending,
    ROUND(SUM(profit), 2) AS total_profit
FROM warehouse.fact_sales

GROUP BY customer_id

ORDER BY total_spending DESC
LIMIT 10;


-- QUERY 11: Identify repeat customers

SELECT
    COUNT(*) AS repeat_customers
FROM (
    SELECT customer_id
    FROM warehouse.fact_sales

    GROUP BY customer_id

    HAVING COUNT(DISTINCT order_id) > 1
) AS repeat_customer_list;


-- QUERY 12: Returned order statistics

SELECT
    COUNT(DISTINCT order_id) AS total_orders,

    COUNT(DISTINCT order_id)
        FILTER (WHERE is_returned)
        AS returned_orders,

    ROUND(
        100.0 *
        COUNT(DISTINCT order_id)
            FILTER (WHERE is_returned)
        /
        NULLIF(COUNT(DISTINCT order_id), 0),
        2
    ) AS return_rate_pct

FROM warehouse.fact_sales;


-- QUERY 13: Shipping method performance

SELECT
    ship_mode,
    COUNT(*) AS transaction_lines,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(AVG(shipping_days), 2)
        AS average_line_shipping_days
FROM warehouse.fact_sales

GROUP BY ship_mode
ORDER BY average_line_shipping_days;


-- QUERY 14: Product category profitability using JOIN

SELECT
    p.category,

    ROUND(SUM(f.sales), 2) AS revenue,
    ROUND(SUM(f.profit), 2) AS profit,

    ROUND(
        SUM(f.profit) /
        NULLIF(SUM(f.sales), 0) * 100,
        2
    ) AS profit_margin_pct

FROM warehouse.fact_sales AS f

INNER JOIN warehouse.dim_product AS p
    ON f.product_key = p.product_key

GROUP BY p.category
ORDER BY revenue DESC;


-- QUERY 15: Annual sales performance

SELECT
    d.year,

    COUNT(DISTINCT f.order_id) AS orders,

    ROUND(SUM(f.sales), 2) AS revenue,

    ROUND(SUM(f.profit), 2) AS profit,

    ROUND(
        SUM(f.profit) /
        NULLIF(SUM(f.sales), 0) * 100,
        2
    ) AS profit_margin_pct

FROM warehouse.fact_sales AS f

INNER JOIN warehouse.dim_date AS d
    ON f.order_date_key = d.date_key

GROUP BY d.year

ORDER BY d.year;
