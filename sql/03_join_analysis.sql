
-- =====================================================
-- RETAILLENS: SQL JOIN AND MULTI-TABLE ANALYSIS
-- Author: Makaita Leslie Mugadza
-- =====================================================

-- QUERY 01: Join sales and product information

SELECT
    f.row_id,
    f.order_id,
    p.product_name,
    p.category,
    p.sub_category,
    f.sales,
    f.quantity,
    f.profit
FROM warehouse.fact_sales AS f

INNER JOIN warehouse.dim_product AS p
    ON f.product_key = p.product_key

ORDER BY f.row_id
LIMIT 10;


-- QUERY 02: Join customer information

SELECT
    f.order_id,
    c.customer_id,
    c.customer_name,
    c.segment,
    f.sales,
    f.profit
FROM warehouse.fact_sales AS f

INNER JOIN warehouse.dim_customer AS c
    ON f.customer_id = c.customer_id

ORDER BY f.row_id
LIMIT 10;


-- QUERY 03: Product subcategory profitability

SELECT
    p.category,
    p.sub_category,

    COUNT(DISTINCT f.order_id) AS orders,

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

GROUP BY
    p.category,
    p.sub_category

ORDER BY profit DESC;


-- QUERY 04: Regional business performance

SELECT
    g.region,

    COUNT(DISTINCT f.order_id) AS orders,

    ROUND(SUM(f.sales), 2) AS revenue,

    ROUND(SUM(f.profit), 2) AS profit,

    ROUND(AVG(f.discount) * 100, 2)
        AS average_discount_pct,

    ROUND(
        SUM(f.profit) /
        NULLIF(SUM(f.sales), 0) * 100,
        2
    ) AS profit_margin_pct

FROM warehouse.fact_sales AS f

INNER JOIN warehouse.dim_geography AS g
    ON f.geography_id = g.geography_id

GROUP BY g.region

ORDER BY revenue DESC;


-- QUERY 05: State and province performance

SELECT
    g.country_region,
    g.state_province,

    ROUND(SUM(f.sales), 2) AS revenue,

    ROUND(SUM(f.profit), 2) AS profit

FROM warehouse.fact_sales AS f

INNER JOIN warehouse.dim_geography AS g
    ON f.geography_id = g.geography_id

GROUP BY
    g.country_region,
    g.state_province

ORDER BY profit DESC;


-- QUERY 06: Loss-making geographical markets

SELECT
    g.country_region,
    g.state_province,

    ROUND(SUM(f.sales), 2) AS revenue,

    ROUND(SUM(f.profit), 2) AS profit

FROM warehouse.fact_sales AS f

INNER JOIN warehouse.dim_geography AS g
    ON f.geography_id = g.geography_id

GROUP BY
    g.country_region,
    g.state_province

HAVING SUM(f.profit) < 0

ORDER BY profit ASC;


-- QUERY 07: Customer segment performance
-- Uses latest customer attributes.

SELECT
    c.segment,

    COUNT(DISTINCT c.customer_id)
        AS total_customers,

    COUNT(DISTINCT f.order_id)
        AS total_orders,

    ROUND(SUM(f.sales), 2) AS revenue,

    ROUND(SUM(f.profit), 2) AS profit,

    ROUND(
        SUM(f.profit) /
        NULLIF(SUM(f.sales), 0) * 100,
        2
    ) AS profit_margin_pct

FROM warehouse.fact_sales AS f

INNER JOIN warehouse.dim_customer AS c
    ON f.customer_id = c.customer_id

GROUP BY c.segment

ORDER BY revenue DESC;


-- QUERY 08: Monthly sales analysis

SELECT
    d.year,
    d.month,
    d.month_name,

    COUNT(DISTINCT f.order_id) AS orders,

    ROUND(SUM(f.sales), 2) AS revenue,

    ROUND(SUM(f.profit), 2) AS profit

FROM warehouse.fact_sales AS f

INNER JOIN warehouse.dim_date AS d
    ON f.order_date_key = d.date_key

GROUP BY
    d.year,
    d.month,
    d.month_name

ORDER BY
    d.year,
    d.month;


-- QUERY 09: Regional category profitability
-- Joining three tables

SELECT
    g.region,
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

INNER JOIN warehouse.dim_geography AS g
    ON f.geography_id = g.geography_id

GROUP BY
    g.region,
    p.category

ORDER BY
    g.region,
    profit DESC;


-- QUERY 10: Annual regional category performance
-- Joining four tables

SELECT
    d.year,
    g.region,
    p.category,

    COUNT(DISTINCT f.order_id) AS orders,

    ROUND(SUM(f.sales), 2) AS revenue,

    ROUND(SUM(f.profit), 2) AS profit

FROM warehouse.fact_sales AS f

INNER JOIN warehouse.dim_product AS p
    ON f.product_key = p.product_key

INNER JOIN warehouse.dim_geography AS g
    ON f.geography_id = g.geography_id

INNER JOIN warehouse.dim_date AS d
    ON f.order_date_key = d.date_key

GROUP BY
    d.year,
    g.region,
    p.category

ORDER BY
    d.year,
    g.region,
    p.category;


-- QUERY 11: Complete transaction information
-- Combining all four dimensions.
-- Date dimension is joined twice.

SELECT
    f.row_id,
    f.order_id,

    od.full_date AS order_date,
    sd.full_date AS ship_date,

    c.customer_name,
    c.segment,

    p.product_name,
    p.category,

    g.country_region,
    g.state_province,
    g.city,
    g.region,

    f.ship_mode,
    f.sales,
    f.quantity,
    f.discount,
    f.profit,
    f.shipping_days,
    f.is_returned

FROM warehouse.fact_sales AS f

INNER JOIN warehouse.dim_customer AS c
    ON f.customer_id = c.customer_id

INNER JOIN warehouse.dim_product AS p
    ON f.product_key = p.product_key

INNER JOIN warehouse.dim_geography AS g
    ON f.geography_id = g.geography_id

INNER JOIN warehouse.dim_date AS od
    ON f.order_date_key = od.date_key

INNER JOIN warehouse.dim_date AS sd
    ON f.ship_date_key = sd.date_key

ORDER BY f.row_id

LIMIT 10;


-- QUERY 12: Customers without transactions
-- LEFT JOIN example

SELECT
    c.customer_id,
    c.customer_name

FROM warehouse.dim_customer AS c

LEFT JOIN warehouse.fact_sales AS f
    ON c.customer_id = f.customer_id

WHERE f.row_id IS NULL;


-- QUERY 13: Products without transactions

SELECT
    p.product_key,
    p.product_name

FROM warehouse.dim_product AS p

LEFT JOIN warehouse.fact_sales AS f
    ON p.product_key = f.product_key

WHERE f.row_id IS NULL;


-- QUERY 14: Calendar dates without orders

SELECT
    d.full_date,
    d.day_name

FROM warehouse.dim_date AS d

LEFT JOIN warehouse.fact_sales AS f
    ON d.date_key = f.order_date_key

WHERE f.row_id IS NULL

ORDER BY d.full_date;


-- QUERY 15: Daily sales including zero-sales days

SELECT
    d.full_date,

    COUNT(DISTINCT f.order_id) AS orders,

    COALESCE(
        ROUND(SUM(f.sales), 2),
        0
    ) AS revenue,

    COALESCE(
        ROUND(SUM(f.profit), 2),
        0
    ) AS profit

FROM warehouse.dim_date AS d

LEFT JOIN warehouse.fact_sales AS f
    ON d.date_key = f.order_date_key

GROUP BY d.full_date

ORDER BY d.full_date

LIMIT 30;


-- QUERY 16: Foreign key integrity audit

SELECT
    COUNT(*) FILTER (
        WHERE c.customer_id IS NULL
    ) AS missing_customers,

    COUNT(*) FILTER (
        WHERE p.product_key IS NULL
    ) AS missing_products,

    COUNT(*) FILTER (
        WHERE g.geography_id IS NULL
    ) AS missing_geographies,

    COUNT(*) FILTER (
        WHERE od.date_key IS NULL
    ) AS missing_order_dates,

    COUNT(*) FILTER (
        WHERE sd.date_key IS NULL
    ) AS missing_ship_dates

FROM warehouse.fact_sales AS f

LEFT JOIN warehouse.dim_customer AS c
    ON f.customer_id = c.customer_id

LEFT JOIN warehouse.dim_product AS p
    ON f.product_key = p.product_key

LEFT JOIN warehouse.dim_geography AS g
    ON f.geography_id = g.geography_id

LEFT JOIN warehouse.dim_date AS od
    ON f.order_date_key = od.date_key

LEFT JOIN warehouse.dim_date AS sd
    ON f.ship_date_key = sd.date_key;


-- QUERY 17: Verify JOINs preserve financial totals

SELECT
    COUNT(*) AS joined_transaction_rows,

    COUNT(DISTINCT f.row_id)
        AS distinct_transaction_rows,

    ROUND(SUM(f.sales), 2) AS total_revenue,

    ROUND(SUM(f.profit), 2) AS total_profit

FROM warehouse.fact_sales AS f

INNER JOIN warehouse.dim_customer AS c
    ON f.customer_id = c.customer_id

INNER JOIN warehouse.dim_product AS p
    ON f.product_key = p.product_key

INNER JOIN warehouse.dim_geography AS g
    ON f.geography_id = g.geography_id

INNER JOIN warehouse.dim_date AS od
    ON f.order_date_key = od.date_key

INNER JOIN warehouse.dim_date AS sd
    ON f.ship_date_key = sd.date_key;
