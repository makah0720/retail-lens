
-- =====================================================
-- RETAILLENS: ANALYTICAL REPORTING VIEWS
-- Author: Makaita Leslie Mugadza
-- =====================================================

BEGIN;

CREATE SCHEMA IF NOT EXISTS analytics;


-- =====================================================
-- VIEW 01: COMPLETE SALES DETAILS
-- =====================================================

CREATE OR REPLACE VIEW analytics.vw_sales_detail AS

SELECT
    f.row_id,
    f.order_id,

    od.full_date AS order_date,
    sd.full_date AS ship_date,

    od.year AS order_year,
    od.quarter AS order_quarter,
    od.month AS order_month,
    od.month_name,

    c.customer_id,
    c.segment,

    p.product_key,
    p.product_id,
    p.product_name,
    p.category,
    p.sub_category,

    g.country_region,
    g.region,
    g.state_province,
    g.city,
    g.postal_code,

    f.ship_mode,
    f.sales,
    f.quantity,
    f.discount,
    f.profit,
    f.estimated_cost,
    f.profit_margin_pct,
    f.shipping_days,
    f.is_returned,
    f.is_loss_making,
    f.is_discounted,

    CASE
        WHEN f.profit > 0 THEN 'Profitable'
        WHEN f.profit < 0 THEN 'Loss Making'
        ELSE 'Break Even'
    END AS profit_status,

    CASE
        WHEN f.discount = 0 THEN 'No Discount'
        WHEN f.discount <= 0.20 THEN 'Low Discount'
        WHEN f.discount <= 0.40 THEN 'Medium Discount'
        ELSE 'High Discount'
    END AS discount_band

FROM warehouse.fact_sales f

JOIN warehouse.dim_customer c
    ON f.customer_id = c.customer_id

JOIN warehouse.dim_product p
    ON f.product_key = p.product_key

JOIN warehouse.dim_geography g
    ON f.geography_id = g.geography_id

JOIN warehouse.dim_date od
    ON f.order_date_key = od.date_key

JOIN warehouse.dim_date sd
    ON f.ship_date_key = sd.date_key;


-- =====================================================
-- VIEW 02: EXECUTIVE BUSINESS KPIs
-- =====================================================

CREATE OR REPLACE VIEW analytics.vw_executive_kpis AS

SELECT
    COUNT(*) AS transaction_lines,

    COUNT(DISTINCT order_id) AS total_orders,

    COUNT(DISTINCT customer_id) AS total_customers,

    COUNT(DISTINCT product_key) AS total_products,

    SUM(sales) AS total_revenue,

    SUM(profit) AS total_profit,

    SUM(estimated_cost) AS total_estimated_cost,

    SUM(quantity) AS total_units,

    ROUND(
        SUM(profit) /
        NULLIF(SUM(sales), 0) * 100,
        2
    ) AS profit_margin_pct,

    ROUND(
        SUM(sales) /
        NULLIF(COUNT(DISTINCT order_id), 0),
        2
    ) AS average_order_value,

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

FROM analytics.vw_sales_detail;


-- =====================================================
-- VIEW 03: MONTHLY SALES PERFORMANCE
-- =====================================================

CREATE OR REPLACE VIEW analytics.vw_monthly_sales AS

WITH monthly_summary AS (

    SELECT
        DATE_TRUNC('month', order_date)::date
            AS month_start,

        SUM(sales) AS revenue,

        SUM(profit) AS profit,

        SUM(quantity) AS units_sold,

        COUNT(DISTINCT order_id) AS orders,

        COUNT(DISTINCT customer_id) AS customers

    FROM analytics.vw_sales_detail

    GROUP BY 1

),

monthly_comparison AS (

    SELECT
        *,

        LAG(revenue) OVER (
            ORDER BY month_start
        ) AS previous_month_revenue

    FROM monthly_summary

)

SELECT
    month_start,

    EXTRACT(YEAR FROM month_start)::integer
        AS year,

    EXTRACT(MONTH FROM month_start)::integer
        AS month,

    revenue,
    profit,
    units_sold,
    orders,
    customers,

    ROUND(
        profit / NULLIF(revenue, 0) * 100,
        2
    ) AS profit_margin_pct,

    ROUND(
        (revenue - previous_month_revenue)
        / NULLIF(previous_month_revenue, 0) * 100,
        2
    ) AS revenue_growth_pct,

    SUM(revenue) OVER (
        ORDER BY month_start
        ROWS BETWEEN UNBOUNDED PRECEDING
        AND CURRENT ROW
    ) AS cumulative_revenue,

    ROUND(
        AVG(revenue) OVER (
            ORDER BY month_start
            ROWS BETWEEN 2 PRECEDING
            AND CURRENT ROW
        ), 2
    ) AS moving_average_3m

FROM monthly_comparison;


-- =====================================================
-- VIEW 04: ANNUAL SALES PERFORMANCE
-- =====================================================

CREATE OR REPLACE VIEW analytics.vw_annual_sales AS

WITH annual_summary AS (

    SELECT
        order_year AS year,

        SUM(sales) AS revenue,

        SUM(profit) AS profit,

        SUM(quantity) AS units_sold,

        COUNT(DISTINCT order_id) AS orders,

        COUNT(DISTINCT customer_id) AS customers

    FROM analytics.vw_sales_detail

    GROUP BY order_year

),

annual_comparison AS (

    SELECT
        *,

        LAG(revenue) OVER (
            ORDER BY year
        ) AS previous_year_revenue,

        LAG(profit) OVER (
            ORDER BY year
        ) AS previous_year_profit

    FROM annual_summary

)

SELECT
    year,
    revenue,
    profit,
    units_sold,
    orders,
    customers,

    ROUND(
        profit / NULLIF(revenue, 0) * 100,
        2
    ) AS profit_margin_pct,

    ROUND(
        (revenue - previous_year_revenue)
        / NULLIF(previous_year_revenue, 0) * 100,
        2
    ) AS revenue_growth_pct,

    ROUND(
        (profit - previous_year_profit)
        / NULLIF(previous_year_profit, 0) * 100,
        2
    ) AS profit_growth_pct

FROM annual_comparison;


-- =====================================================
-- VIEW 05: PRODUCT PERFORMANCE
-- =====================================================

CREATE OR REPLACE VIEW analytics.vw_product_performance AS

WITH product_summary AS (

    SELECT
        product_key,
        product_id,
        product_name,
        category,
        sub_category,

        SUM(sales) AS revenue,

        SUM(profit) AS profit,

        SUM(quantity) AS units_sold,

        COUNT(DISTINCT order_id) AS orders,

        COUNT(DISTINCT customer_id) AS customers,

        AVG(discount) * 100 AS average_discount_pct

    FROM analytics.vw_sales_detail

    GROUP BY
        product_key,
        product_id,
        product_name,
        category,
        sub_category

)

SELECT
    *,

    ROUND(
        profit / NULLIF(revenue, 0) * 100,
        2
    ) AS profit_margin_pct,

    CASE
        WHEN profit > 0 THEN 'Profitable'
        WHEN profit < 0 THEN 'Loss Making'
        ELSE 'Break Even'
    END AS profit_status,

    RANK() OVER (
        ORDER BY revenue DESC
    ) AS revenue_rank,

    RANK() OVER (
        ORDER BY profit DESC
    ) AS profit_rank,

    ROUND(
        revenue /
        NULLIF(SUM(revenue) OVER (), 0) * 100,
        4
    ) AS revenue_share_pct

FROM product_summary;


-- =====================================================
-- VIEW 06: CATEGORY PERFORMANCE
-- =====================================================

CREATE OR REPLACE VIEW analytics.vw_category_performance AS

SELECT
    category,
    sub_category,

    COUNT(DISTINCT product_key) AS products,

    COUNT(DISTINCT order_id) AS orders,

    SUM(sales) AS revenue,

    SUM(profit) AS profit,

    SUM(quantity) AS units_sold,

    ROUND(
        SUM(profit) /
        NULLIF(SUM(sales), 0) * 100,
        2
    ) AS profit_margin_pct,

    ROUND(
        AVG(discount) * 100,
        2
    ) AS average_discount_pct

FROM analytics.vw_sales_detail

GROUP BY category, sub_category;


-- =====================================================
-- VIEW 07: CUSTOMER PERFORMANCE
-- =====================================================

CREATE OR REPLACE VIEW analytics.vw_customer_performance AS

WITH customer_summary AS (

    SELECT
        customer_id,
        segment,

        COUNT(DISTINCT order_id) AS total_orders,

        SUM(sales) AS total_spending,

        SUM(profit) AS total_profit,

        SUM(quantity) AS total_units,

        MIN(order_date) AS first_purchase_date,

        MAX(order_date) AS last_purchase_date

    FROM analytics.vw_sales_detail

    GROUP BY customer_id, segment

)

SELECT
    *,

    ROUND(
        total_spending /
        NULLIF(total_orders, 0),
        2
    ) AS average_order_value,

    CASE
        WHEN total_orders > 1
            THEN 'Repeat Customer'
        ELSE 'One-Time Customer'
    END AS customer_type,

    CASE
        WHEN total_profit > 0 THEN 'Profitable'
        WHEN total_profit < 0 THEN 'Loss Making'
        ELSE 'Break Even'
    END AS profit_status,

    RANK() OVER (
        ORDER BY total_spending DESC
    ) AS spending_rank,

    NTILE(4) OVER (
        ORDER BY total_spending DESC, customer_id
    ) AS spending_quartile

FROM customer_summary;


-- =====================================================
-- VIEW 08: REGIONAL PERFORMANCE
-- =====================================================

CREATE OR REPLACE VIEW analytics.vw_regional_performance AS

SELECT
    country_region,
    region,
    state_province,
    city,

    COUNT(DISTINCT customer_id) AS customers,

    COUNT(DISTINCT order_id) AS orders,

    SUM(sales) AS revenue,

    SUM(profit) AS profit,

    SUM(quantity) AS units_sold,

    ROUND(
        SUM(profit) /
        NULLIF(SUM(sales), 0) * 100,
        2
    ) AS profit_margin_pct,

    ROUND(
        AVG(discount) * 100,
        2
    ) AS average_discount_pct,

    COUNT(DISTINCT order_id)
        FILTER (WHERE is_returned)
        AS returned_orders

FROM analytics.vw_sales_detail

GROUP BY
    country_region,
    region,
    state_province,
    city;


-- =====================================================
-- VIEW 09: DISCOUNT PERFORMANCE
-- =====================================================

CREATE OR REPLACE VIEW analytics.vw_discount_performance AS

SELECT
    discount_band,

    discount * 100 AS discount_pct,

    COUNT(*) AS transaction_lines,

    SUM(sales) AS revenue,

    SUM(profit) AS profit,

    ROUND(
        SUM(profit) /
        NULLIF(SUM(sales), 0) * 100,
        2
    ) AS profit_margin_pct,

    COUNT(*) FILTER (
        WHERE profit < 0
    ) AS loss_making_lines,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE profit < 0
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS loss_making_rate_pct

FROM analytics.vw_sales_detail

GROUP BY discount_band, discount;


-- =====================================================
-- VIEW 10: ORDER-LEVEL PERFORMANCE
-- =====================================================

CREATE OR REPLACE VIEW analytics.vw_order_performance AS

WITH order_summary AS (

    SELECT
        order_id,

        MIN(customer_id) AS customer_id,

        MIN(order_date) AS order_date,

        MAX(ship_date) AS ship_date,

        MIN(ship_mode) AS ship_mode,

        COUNT(DISTINCT ship_mode)
            AS shipping_mode_count,

        COUNT(*) AS transaction_lines,

        SUM(sales) AS order_revenue,

        SUM(profit) AS order_profit,

        SUM(quantity) AS order_quantity,

        MAX(shipping_days) AS shipping_days,

        BOOL_OR(is_returned) AS is_returned

    FROM analytics.vw_sales_detail

    GROUP BY order_id

)

SELECT
    *,

    CASE
        WHEN shipping_days = 0 THEN 'Same Day'
        WHEN shipping_days <= 2 THEN '1-2 Days'
        WHEN shipping_days <= 5 THEN '3-5 Days'
        ELSE '6+ Days'
    END AS shipping_band,

    shipping_days > 5 AS is_slow_shipping,

    CASE
        WHEN is_returned THEN 'Returned'
        ELSE 'Not Marked Returned'
    END AS return_status

FROM order_summary;


-- =====================================================
-- VIEW 11: SHIPPING PERFORMANCE
-- =====================================================

CREATE OR REPLACE VIEW analytics.vw_shipping_performance AS

SELECT
    CASE
        WHEN shipping_mode_count > 1 THEN 'Mixed'
        ELSE ship_mode
    END AS ship_mode,

    COUNT(*) AS total_orders,

    ROUND(
        AVG(shipping_days),
        2
    ) AS average_shipping_days,

    COUNT(*) FILTER (
        WHERE is_returned
    ) AS returned_orders,

    COUNT(*) FILTER (
        WHERE is_slow_shipping
    ) AS slow_shipping_orders,

    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE is_returned
        ) / NULLIF(COUNT(*), 0),
        2
    ) AS return_rate_pct,

    SUM(order_revenue) AS revenue,

    SUM(order_profit) AS profit

FROM analytics.vw_order_performance

GROUP BY 1;


-- =====================================================
-- VIEW 12: CUSTOMER RFM METRICS
-- =====================================================

CREATE OR REPLACE VIEW analytics.vw_customer_rfm AS

WITH reference_date AS (

    SELECT
        MAX(order_date) + 1 AS snapshot_date

    FROM analytics.vw_sales_detail

)

SELECT
    c.customer_id,
    c.segment,

    r.snapshot_date,

    r.snapshot_date - c.last_purchase_date
        AS recency_days,

    c.total_orders AS frequency,

    c.total_spending AS monetary,

    c.total_profit,

    c.customer_type,

    c.spending_quartile

FROM analytics.vw_customer_performance c

CROSS JOIN reference_date r;


COMMIT;


-- =====================================================
-- VALIDATION 01: LIST ALL ANALYTICAL VIEWS
-- =====================================================

SELECT
    table_schema,
    table_name

FROM information_schema.views

WHERE table_schema = 'analytics'

ORDER BY table_name;


-- =====================================================
-- VALIDATION 02: COUNT REPORTING RECORDS
-- =====================================================

SELECT
    'sales_detail' AS view_name,
    COUNT(*) AS total_records
FROM analytics.vw_sales_detail

UNION ALL

SELECT
    'executive_kpis', COUNT(*)
FROM analytics.vw_executive_kpis

UNION ALL

SELECT
    'monthly_sales', COUNT(*)
FROM analytics.vw_monthly_sales

UNION ALL

SELECT
    'annual_sales', COUNT(*)
FROM analytics.vw_annual_sales

UNION ALL

SELECT
    'product_performance', COUNT(*)
FROM analytics.vw_product_performance

UNION ALL

SELECT
    'customer_performance', COUNT(*)
FROM analytics.vw_customer_performance

UNION ALL

SELECT
    'order_performance', COUNT(*)
FROM analytics.vw_order_performance

UNION ALL

SELECT
    'customer_rfm', COUNT(*)
FROM analytics.vw_customer_rfm;


-- =====================================================
-- VALIDATION 03: PRODUCT CLASSIFICATION
-- =====================================================

SELECT
    profit_status,
    COUNT(*) AS products

FROM analytics.vw_product_performance

GROUP BY profit_status

ORDER BY products DESC;


-- =====================================================
-- VALIDATION 04: EXECUTIVE KPIs
-- =====================================================

SELECT *
FROM analytics.vw_executive_kpis;


-- =====================================================
-- VALIDATION 05: ORDER CONSISTENCY
-- =====================================================

SELECT
    COUNT(*) AS total_orders,

    COUNT(*) FILTER (
        WHERE shipping_mode_count > 1
    ) AS mixed_shipping_mode_orders

FROM analytics.vw_order_performance;


-- =====================================================
-- VALIDATION 06: FINAL FINANCIAL RECONCILIATION
-- =====================================================

WITH warehouse_totals AS (

    SELECT
        SUM(sales) AS revenue,
        SUM(profit) AS profit

    FROM warehouse.fact_sales

)

SELECT

    (
        SELECT COUNT(*)
        FROM information_schema.views
        WHERE table_schema = 'analytics'
    ) AS analytical_views,

    (
        SELECT COUNT(*)
        FROM analytics.vw_sales_detail
    ) AS sales_detail_rows,

    ROUND(w.revenue, 2) AS total_revenue,

    ROUND(w.profit, 2) AS total_profit,

    w.revenue = (
        SELECT SUM(revenue)
        FROM analytics.vw_product_performance
    ) AS product_revenue_check,

    w.profit = (
        SELECT SUM(profit)
        FROM analytics.vw_product_performance
    ) AS product_profit_check,

    w.revenue = (
        SELECT SUM(total_spending)
        FROM analytics.vw_customer_performance
    ) AS customer_revenue_check,

    w.revenue = (
        SELECT SUM(revenue)
        FROM analytics.vw_monthly_sales
    ) AS monthly_revenue_check,

    w.revenue = (
        SELECT SUM(order_revenue)
        FROM analytics.vw_order_performance
    ) AS order_revenue_check,

    w.profit = (
        SELECT SUM(order_profit)
        FROM analytics.vw_order_performance
    ) AS order_profit_check

FROM warehouse_totals w;
