
-- =====================================================
-- RETAILLENS: CONDITIONAL BUSINESS ANALYSIS
-- Author: Makaita Leslie Mugadza
-- =====================================================


-- QUERY 01: Transaction profitability classification

SELECT
    row_id,
    order_id,
    sales,
    profit,

    CASE
        WHEN profit > 0 THEN 'Profitable'
        WHEN profit < 0 THEN 'Loss Making'
        ELSE 'Break Even'
    END AS profit_status

FROM warehouse.fact_sales
ORDER BY row_id
LIMIT 20;


-- QUERY 02: Profitability distribution

SELECT

    CASE
        WHEN profit > 0 THEN 'Profitable'
        WHEN profit < 0 THEN 'Loss Making'
        ELSE 'Break Even'
    END AS profit_status,

    COUNT(*) AS transaction_lines,

    ROUND(SUM(sales), 2) AS revenue,

    ROUND(SUM(profit), 2) AS net_profit

FROM warehouse.fact_sales

GROUP BY 1

ORDER BY net_profit DESC;


-- QUERY 03: Discount classification

SELECT
    row_id,
    sales,
    profit,

    ROUND(discount * 100, 2) AS discount_pct,

    CASE
        WHEN discount = 0 THEN 'No Discount'
        WHEN discount <= 0.20 THEN 'Low Discount'
        WHEN discount <= 0.40 THEN 'Medium Discount'
        ELSE 'High Discount'
    END AS discount_band

FROM warehouse.fact_sales
ORDER BY row_id
LIMIT 20;


-- QUERY 04: Discount band profitability

SELECT

    CASE
        WHEN discount = 0 THEN 'No Discount'
        WHEN discount <= 0.20 THEN 'Low Discount'
        WHEN discount <= 0.40 THEN 'Medium Discount'
        ELSE 'High Discount'
    END AS discount_band,

    COUNT(*) AS transaction_lines,

    ROUND(SUM(sales), 2) AS revenue,

    ROUND(SUM(profit), 2) AS profit,

    ROUND(
        SUM(profit) /
        NULLIF(SUM(sales), 0) * 100,
        2
    ) AS profit_margin_pct

FROM warehouse.fact_sales

GROUP BY 1
ORDER BY profit DESC;


-- QUERY 05: Conditional aggregation

SELECT

    COUNT(*) AS total_transactions,

    SUM(
        CASE WHEN profit > 0
        THEN 1 ELSE 0 END
    ) AS profitable_transactions,

    SUM(
        CASE WHEN profit < 0
        THEN 1 ELSE 0 END
    ) AS loss_making_transactions,

    SUM(
        CASE WHEN profit = 0
        THEN 1 ELSE 0 END
    ) AS break_even_transactions,

    SUM(
        CASE WHEN discount > 0
        THEN 1 ELSE 0 END
    ) AS discounted_transactions

FROM warehouse.fact_sales;


-- QUERY 06: Discounted versus non-discounted sales

SELECT

    ROUND(
        SUM(
            CASE WHEN discount > 0
            THEN sales ELSE 0 END
        ), 2
    ) AS discounted_revenue,

    ROUND(
        SUM(
            CASE WHEN discount = 0
            THEN sales ELSE 0 END
        ), 2
    ) AS non_discounted_revenue,

    ROUND(
        SUM(
            CASE WHEN discount > 0
            THEN profit ELSE 0 END
        ), 2
    ) AS discounted_profit,

    ROUND(
        SUM(
            CASE WHEN discount = 0
            THEN profit ELSE 0 END
        ), 2
    ) AS non_discounted_profit

FROM warehouse.fact_sales;


-- QUERY 07: Category-level discount performance

SELECT
    p.category,

    ROUND(
        SUM(
            CASE WHEN f.discount > 0
            THEN f.profit ELSE 0 END
        ), 2
    ) AS discounted_profit,

    ROUND(
        SUM(
            CASE WHEN f.discount = 0
            THEN f.profit ELSE 0 END
        ), 2
    ) AS non_discounted_profit,

    ROUND(SUM(f.profit), 2) AS total_profit

FROM warehouse.fact_sales f

JOIN warehouse.dim_product p
    ON f.product_key = p.product_key

GROUP BY p.category
ORDER BY total_profit DESC;


-- QUERY 08: Regional profitability indicators

SELECT
    g.region,

    COUNT(*) AS transaction_lines,

    SUM(
        CASE WHEN f.profit < 0
        THEN 1 ELSE 0 END
    ) AS loss_making_lines,

    ROUND(
        100.0 * SUM(
            CASE WHEN f.profit < 0
            THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS loss_making_rate_pct,

    ROUND(AVG(f.discount) * 100, 2)
        AS average_discount_pct,

    ROUND(SUM(f.profit), 2) AS total_profit

FROM warehouse.fact_sales f

JOIN warehouse.dim_geography g
    ON f.geography_id = g.geography_id

GROUP BY g.region
ORDER BY loss_making_rate_pct DESC;


-- QUERY 09: Order-level shipping classification
-- First aggregate to one record per order.

SELECT

    CASE
        WHEN shipping_days = 0 THEN 'Same Day'
        WHEN shipping_days <= 2 THEN '1-2 Days'
        WHEN shipping_days <= 5 THEN '3-5 Days'
        ELSE '6+ Days'
    END AS shipping_band,

    COUNT(*) AS total_orders,

    SUM(
        CASE WHEN is_returned
        THEN 1 ELSE 0 END
    ) AS returned_orders,

    ROUND(
        100.0 * SUM(
            CASE WHEN is_returned
            THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS return_rate_pct

FROM (
    SELECT
        order_id,
        MAX(shipping_days) AS shipping_days,
        BOOL_OR(is_returned) AS is_returned

    FROM warehouse.fact_sales
    GROUP BY order_id
) AS order_level

GROUP BY 1
ORDER BY 1;


-- QUERY 10: Slow shipping indicators

SELECT

    COUNT(*) AS total_orders,

    SUM(
        CASE WHEN shipping_days > 5
        THEN 1 ELSE 0 END
    ) AS slow_shipping_orders,

    SUM(
        CASE WHEN shipping_days <= 5
        THEN 1 ELSE 0 END
    ) AS regular_shipping_orders,

    ROUND(
        100.0 * SUM(
            CASE WHEN shipping_days > 5
            THEN 1 ELSE 0 END
        ) / COUNT(*),
        2
    ) AS slow_shipping_rate_pct

FROM (
    SELECT
        order_id,
        MAX(shipping_days) AS shipping_days

    FROM warehouse.fact_sales
    GROUP BY order_id
) AS order_level;


-- QUERY 11: Return status financial comparison

SELECT

    CASE
        WHEN is_returned THEN 'Returned'
        ELSE 'Not Marked Returned'
    END AS return_status,

    COUNT(*) AS total_orders,

    ROUND(SUM(revenue), 2) AS revenue,

    ROUND(SUM(profit), 2) AS recorded_profit

FROM (
    SELECT
        order_id,
        BOOL_OR(is_returned) AS is_returned,
        SUM(sales) AS revenue,
        SUM(profit) AS profit

    FROM warehouse.fact_sales
    GROUP BY order_id
) AS order_level

GROUP BY 1
ORDER BY revenue DESC;


-- QUERY 12: Customer spending classification
-- Illustrative fixed business thresholds.

SELECT

    CASE
        WHEN total_spending >= 5000
            THEN 'High Value'
        WHEN total_spending >= 2000
            THEN 'Medium Value'
        ELSE 'Low Value'
    END AS customer_value,

    COUNT(*) AS total_customers,

    ROUND(SUM(total_spending), 2)
        AS total_revenue,

    ROUND(SUM(total_profit), 2)
        AS total_profit

FROM (
    SELECT
        customer_id,
        SUM(sales) AS total_spending,
        SUM(profit) AS total_profit

    FROM warehouse.fact_sales
    GROUP BY customer_id
) AS customer_level

GROUP BY 1
ORDER BY total_revenue DESC;


-- QUERY 13: Product profitability classification

SELECT

    CASE
        WHEN total_profit > 0 THEN 'Profitable'
        WHEN total_profit < 0 THEN 'Loss Making'
        ELSE 'Break Even'
    END AS product_status,

    COUNT(*) AS total_products,

    ROUND(SUM(total_revenue), 2) AS revenue,

    ROUND(SUM(total_profit), 2) AS net_profit

FROM (
    SELECT
        product_key,
        SUM(sales) AS total_revenue,
        SUM(profit) AS total_profit

    FROM warehouse.fact_sales
    GROUP BY product_key
) AS product_level

GROUP BY 1
ORDER BY net_profit DESC;


-- QUERY 14: Identify high-revenue, loss-making products

SELECT
    p.product_name,

    ROUND(SUM(f.sales), 2) AS revenue,

    ROUND(SUM(f.profit), 2) AS profit,

    CASE
        WHEN SUM(f.sales) >= 1184.18
             AND SUM(f.profit) < 0
            THEN 'Priority Review'

        WHEN SUM(f.profit) < 0
            THEN 'Loss Making'

        ELSE 'Other'
    END AS management_priority

FROM warehouse.fact_sales f

JOIN warehouse.dim_product p
    ON f.product_key = p.product_key

GROUP BY
    p.product_key,
    p.product_name

HAVING SUM(f.profit) < 0

ORDER BY revenue DESC

LIMIT 20;


-- QUERY 15: PostgreSQL FILTER alternative

SELECT

    COUNT(*) FILTER (
        WHERE profit > 0
    ) AS profitable_transactions,

    COUNT(*) FILTER (
        WHERE profit < 0
    ) AS loss_making_transactions,

    COUNT(*) FILTER (
        WHERE profit = 0
    ) AS break_even_transactions,

    COUNT(*) FILTER (
        WHERE discount > 0.40
    ) AS high_discount_transactions,

    ROUND(
        SUM(profit) FILTER (
            WHERE discount > 0.40
        ), 2
    ) AS high_discount_net_profit

FROM warehouse.fact_sales;


-- QUERY 16: Conditional analysis validation

SELECT

    COUNT(*) AS total_transactions,

    COUNT(*) FILTER (
        WHERE profit > 0
    )

    + COUNT(*) FILTER (
        WHERE profit < 0
    )

    + COUNT(*) FILTER (
        WHERE profit = 0
    ) AS classified_transactions,

    ROUND(SUM(profit), 2) AS total_profit,

    ROUND(

        SUM(
            CASE WHEN discount > 0
            THEN profit ELSE 0 END
        )

        +

        SUM(
            CASE WHEN discount = 0
            THEN profit ELSE 0 END
        ),

        2
    ) AS reconciled_profit,

    COUNT(*) = (

        COUNT(*) FILTER (WHERE profit > 0)

        + COUNT(*) FILTER (WHERE profit < 0)

        + COUNT(*) FILTER (WHERE profit = 0)

    ) AS classification_check_passed

FROM warehouse.fact_sales;


-- QUERY 17: Final operational and product validation

SELECT

    (
        SELECT COUNT(*)
        FROM (
            SELECT product_key
            FROM warehouse.fact_sales
            GROUP BY product_key
            HAVING SUM(profit) < 0
        ) AS loss_products
    ) AS loss_making_products,

    (
        SELECT COUNT(*)
        FROM (
            SELECT order_id
            FROM warehouse.fact_sales
            GROUP BY order_id
            HAVING MAX(shipping_days) > 5
        ) AS slow_orders
    ) AS slow_shipping_orders,

    COUNT(DISTINCT order_id)
        FILTER (WHERE is_returned)
        AS returned_orders,

    COUNT(*) FILTER (
        WHERE discount > 0.40
    ) AS high_discount_transactions,

    ROUND(
        SUM(profit) FILTER (
            WHERE discount > 0.40
        ), 2
    ) AS high_discount_net_profit

FROM warehouse.fact_sales;
