
-- =====================================================
-- RETAILLENS: SUBQUERIES AND CTE ANALYSIS
-- Author: Makaita Leslie Mugadza
-- =====================================================


-- QUERY 01: Transactions above average sales
-- Scalar subquery

SELECT
    row_id,
    order_id,
    sales,
    profit

FROM warehouse.fact_sales

WHERE sales > (
    SELECT AVG(sales)
    FROM warehouse.fact_sales
)

ORDER BY sales DESC
LIMIT 20;


-- QUERY 02: Customers spending above average
-- Multiple CTEs

WITH customer_summary AS (

    SELECT
        customer_id,
        SUM(sales) AS total_spending,
        SUM(profit) AS total_profit

    FROM warehouse.fact_sales
    GROUP BY customer_id

),

customer_benchmark AS (

    SELECT AVG(total_spending) AS average_spending
    FROM customer_summary

)

SELECT
    c.customer_id,
    c.customer_name,

    ROUND(cs.total_spending, 2)
        AS total_spending,

    ROUND(cs.total_profit, 2)
        AS total_profit,

    ROUND(cb.average_spending, 2)
        AS average_customer_spending

FROM customer_summary cs

JOIN warehouse.dim_customer c
    ON cs.customer_id = c.customer_id

CROSS JOIN customer_benchmark cb

WHERE cs.total_spending > cb.average_spending

ORDER BY cs.total_spending DESC
LIMIT 20;


-- QUERY 03: Product profitability summary

WITH product_summary AS (

    SELECT
        product_key,
        SUM(sales) AS revenue,
        SUM(profit) AS profit

    FROM warehouse.fact_sales
    GROUP BY product_key

)

SELECT

    COUNT(*) AS total_products,

    COUNT(*) FILTER (
        WHERE profit > 0
    ) AS profitable_products,

    COUNT(*) FILTER (
        WHERE profit < 0
    ) AS loss_making_products,

    COUNT(*) FILTER (
        WHERE profit = 0
    ) AS break_even_products,

    ROUND(
        SUM(profit) FILTER (
            WHERE profit < 0
        ), 2
    ) AS combined_negative_profit

FROM product_summary;


-- QUERY 04: Products generating above-average
-- revenue but recording losses

WITH product_summary AS (

    SELECT
        product_key,
        SUM(sales) AS revenue,
        SUM(profit) AS profit

    FROM warehouse.fact_sales
    GROUP BY product_key

),

product_benchmark AS (

    SELECT AVG(revenue) AS average_revenue
    FROM product_summary

)

SELECT
    p.product_name,
    p.category,

    ROUND(ps.revenue, 2) AS revenue,
    ROUND(ps.profit, 2) AS profit,

    ROUND(pb.average_revenue, 2)
        AS revenue_benchmark

FROM product_summary ps

JOIN warehouse.dim_product p
    ON ps.product_key = p.product_key

CROSS JOIN product_benchmark pb

WHERE ps.revenue > pb.average_revenue
AND ps.profit < 0

ORDER BY ps.revenue DESC
LIMIT 20;


-- QUERY 05: Customer purchase behaviour

WITH customer_orders AS (

    SELECT
        customer_id,

        COUNT(DISTINCT order_id)
            AS total_orders,

        SUM(sales) AS total_spending

    FROM warehouse.fact_sales
    GROUP BY customer_id

)

SELECT

    CASE
        WHEN total_orders > 1
            THEN 'Repeat Customer'
        ELSE 'One-Time Customer'
    END AS customer_type,

    COUNT(*) AS customers,

    ROUND(SUM(total_spending), 2)
        AS total_revenue,

    ROUND(AVG(total_orders), 2)
        AS average_orders

FROM customer_orders

GROUP BY 1
ORDER BY customers DESC;


-- QUERY 06: Order-level business KPIs
-- One row per order before calculating averages

WITH order_summary AS (

    SELECT
        order_id,
        SUM(sales) AS order_revenue,
        SUM(profit) AS order_profit,
        SUM(quantity) AS order_quantity,
        MAX(shipping_days) AS shipping_days,
        BOOL_OR(is_returned) AS is_returned

    FROM warehouse.fact_sales
    GROUP BY order_id

)

SELECT

    COUNT(*) AS total_orders,

    ROUND(AVG(order_revenue), 2)
        AS average_order_value,

    ROUND(AVG(order_quantity), 2)
        AS average_units_per_order,

    ROUND(AVG(shipping_days), 2)
        AS average_shipping_days,

    COUNT(*) FILTER (
        WHERE is_returned
    ) AS returned_orders,

    ROUND(
        100.0 *
        COUNT(*) FILTER (WHERE is_returned)
        / NULLIF(COUNT(*), 0),
        2
    ) AS return_rate_pct

FROM order_summary;


-- QUERY 07: Shipping duration and returns

WITH order_summary AS (

    SELECT
        order_id,
        MAX(shipping_days) AS shipping_days,
        BOOL_OR(is_returned) AS is_returned

    FROM warehouse.fact_sales
    GROUP BY order_id

),

shipping_classification AS (

    SELECT
        order_id,
        is_returned,

        CASE
            WHEN shipping_days > 5
                THEN 'Above 5 Days'
            ELSE 'Within 5 Days'
        END AS shipping_group

    FROM order_summary

)

SELECT

    shipping_group,

    COUNT(*) AS total_orders,

    COUNT(*) FILTER (
        WHERE is_returned
    ) AS returned_orders,

    ROUND(
        100.0 *
        COUNT(*) FILTER (WHERE is_returned)
        / NULLIF(COUNT(*), 0),
        2
    ) AS return_rate_pct

FROM shipping_classification

GROUP BY shipping_group
ORDER BY shipping_group;


-- QUERY 08: Monthly performance benchmark

WITH monthly_sales AS (

    SELECT
        d.year,
        d.month,
        SUM(f.sales) AS revenue,
        SUM(f.profit) AS profit

    FROM warehouse.fact_sales f

    JOIN warehouse.dim_date d
        ON f.order_date_key = d.date_key

    GROUP BY d.year, d.month

),

monthly_benchmark AS (

    SELECT AVG(revenue) AS average_monthly_revenue
    FROM monthly_sales

)

SELECT
    ms.year,
    ms.month,

    ROUND(ms.revenue, 2) AS revenue,

    ROUND(ms.profit, 2) AS profit,

    ROUND(mb.average_monthly_revenue, 2)
        AS average_monthly_revenue,

    CASE
        WHEN ms.revenue > mb.average_monthly_revenue
            THEN 'Above Average'
        ELSE 'Average or Below'
    END AS revenue_performance

FROM monthly_sales ms

CROSS JOIN monthly_benchmark mb

ORDER BY ms.year, ms.month;


-- QUERY 09: Loss-making months

WITH monthly_profit AS (

    SELECT
        d.year,
        d.month,
        SUM(f.sales) AS revenue,
        SUM(f.profit) AS profit

    FROM warehouse.fact_sales f

    JOIN warehouse.dim_date d
        ON f.order_date_key = d.date_key

    GROUP BY d.year, d.month

)

SELECT
    year,
    month,

    ROUND(revenue, 2) AS revenue,
    ROUND(profit, 2) AS profit

FROM monthly_profit

WHERE profit < 0

ORDER BY profit;


-- QUERY 10: Regional performance benchmarks

WITH regional_summary AS (

    SELECT
        g.region,
        SUM(f.sales) AS revenue,
        SUM(f.profit) AS profit

    FROM warehouse.fact_sales f

    JOIN warehouse.dim_geography g
        ON f.geography_id = g.geography_id

    GROUP BY g.region

),

business_benchmark AS (

    SELECT

        SUM(profit) /
        NULLIF(SUM(revenue), 0) * 100
            AS business_margin

    FROM regional_summary

)

SELECT
    rs.region,

    ROUND(rs.revenue, 2) AS revenue,

    ROUND(rs.profit, 2) AS profit,

    ROUND(
        rs.profit /
        NULLIF(rs.revenue, 0) * 100,
        2
    ) AS regional_margin_pct,

    ROUND(bb.business_margin, 2)
        AS business_margin_pct,

    CASE

        WHEN rs.profit /
             NULLIF(rs.revenue, 0) * 100
             < bb.business_margin

            THEN 'Below Business Margin'

        ELSE 'At or Above Business Margin'

    END AS performance_status

FROM regional_summary rs

CROSS JOIN business_benchmark bb

ORDER BY regional_margin_pct DESC;


-- QUERY 11: Customer recency, frequency and monetary
-- Preliminary RFM metrics

WITH reference_date AS (

    SELECT
        MAX(d.full_date) + 1 AS snapshot_date

    FROM warehouse.fact_sales f

    JOIN warehouse.dim_date d
        ON f.order_date_key = d.date_key

),

customer_summary AS (

    SELECT
        f.customer_id,

        MAX(d.full_date) AS last_purchase_date,

        COUNT(DISTINCT f.order_id) AS frequency,

        SUM(f.sales) AS monetary,

        SUM(f.profit) AS total_profit

    FROM warehouse.fact_sales f

    JOIN warehouse.dim_date d
        ON f.order_date_key = d.date_key

    GROUP BY f.customer_id

)

SELECT
    cs.customer_id,

    rd.snapshot_date,

    rd.snapshot_date - cs.last_purchase_date
        AS recency_days,

    cs.frequency,

    ROUND(cs.monetary, 2) AS monetary,

    ROUND(cs.total_profit, 2)
        AS total_profit

FROM customer_summary cs

CROSS JOIN reference_date rd

ORDER BY cs.monetary DESC
LIMIT 20;


-- QUERY 12: Final CTE reconciliation

WITH product_summary AS (

    SELECT
        product_key,
        SUM(sales) AS revenue,
        SUM(profit) AS profit

    FROM warehouse.fact_sales
    GROUP BY product_key

),

customer_summary AS (

    SELECT
        customer_id,
        COUNT(DISTINCT order_id) AS total_orders,
        SUM(sales) AS revenue,
        SUM(profit) AS profit

    FROM warehouse.fact_sales
    GROUP BY customer_id

),

order_summary AS (

    SELECT
        order_id,
        SUM(sales) AS revenue,
        SUM(profit) AS profit,
        MAX(shipping_days) AS shipping_days,
        BOOL_OR(is_returned) AS is_returned

    FROM warehouse.fact_sales
    GROUP BY order_id

)

SELECT

    (SELECT COUNT(*)
     FROM product_summary)
        AS total_products,

    (SELECT COUNT(*)
     FROM product_summary
     WHERE profit < 0)
        AS loss_making_products,

    (SELECT COUNT(*)
     FROM product_summary
     WHERE profit = 0)
        AS break_even_products,

    (SELECT COUNT(*)
     FROM customer_summary)
        AS total_customers,

    (SELECT COUNT(*)
     FROM customer_summary
     WHERE total_orders > 1)
        AS repeat_customers,

    (SELECT COUNT(*)
     FROM order_summary)
        AS total_orders,

    (SELECT COUNT(*)
     FROM order_summary
     WHERE is_returned)
        AS returned_orders,

    (SELECT COUNT(*)
     FROM order_summary
     WHERE shipping_days > 5)
        AS slow_shipping_orders,

    (SELECT SUM(revenue)
     FROM product_summary)

     =

    (SELECT SUM(revenue)
     FROM customer_summary)

     AND

    (SELECT SUM(revenue)
     FROM customer_summary)

     =

    (SELECT SUM(revenue)
     FROM order_summary)

        AS revenue_reconciliation,

    (SELECT SUM(profit)
     FROM product_summary)

     =

    (SELECT SUM(profit)
     FROM customer_summary)

     AND

    (SELECT SUM(profit)
     FROM customer_summary)

     =

    (SELECT SUM(profit)
     FROM order_summary)

        AS profit_reconciliation;
