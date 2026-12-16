-- =====================================================
-- RETAILLENS: INDEPENDENT SQL TECHNICAL ASSESSMENT
-- =====================================================

-- QUESTION 01: Basic filtering
SELECT order_id, sales, profit
FROM warehouse.fact_sales
WHERE sales > 1000;


-- =====================================================
-- QUESTION 02: Aggregation
-- Calculate total revenue, profit and quantity sold
-- =====================================================

SELECT
    ROUND(SUM(sales), 2) AS total_revenue,
    ROUND(SUM(profit), 2) AS total_profit,
    SUM(quantity) AS total_units_sold
FROM warehouse.fact_sales;


-- =====================================================
-- QUESTION 03: GROUP BY
-- Calculate revenue for each shipping method
-- =====================================================

SELECT
    ship_mode,
    ROUND(SUM(sales), 2) AS total_revenue
FROM warehouse.fact_sales
GROUP BY ship_mode
ORDER BY total_revenue DESC;


-- =====================================================
-- QUESTION 04: HAVING
-- Identify products with negative total profit
-- =====================================================

SELECT
    product_key,
    ROUND(SUM(sales), 2) AS total_revenue,
    ROUND(SUM(profit), 2) AS total_profit
FROM warehouse.fact_sales
GROUP BY product_key
HAVING SUM(profit) < 0
ORDER BY total_profit ASC;


-- =====================================================
-- QUESTION 05: SQL JOIN
-- Calculate revenue and profit by product category
-- =====================================================

SELECT
    p.category,
    ROUND(SUM(f.sales), 2) AS total_revenue,
    ROUND(SUM(f.profit), 2) AS total_profit
FROM warehouse.fact_sales f

INNER JOIN warehouse.dim_product p
    ON f.product_key = p.product_key

GROUP BY p.category
ORDER BY total_profit DESC;


-- =====================================================
-- QUESTION 06: Conditional aggregation
-- Count profitable, loss-making and break-even lines
-- =====================================================

SELECT
    COUNT(*) AS total_transactions,

    COUNT(*) FILTER (
        WHERE profit > 0
    ) AS profitable_transactions,

    COUNT(*) FILTER (
        WHERE profit < 0
    ) AS loss_making_transactions,

    COUNT(*) FILTER (
        WHERE profit = 0
    ) AS break_even_transactions

FROM warehouse.fact_sales;


-- =====================================================
-- QUESTION 07: Subquery
-- Identify transactions above average sales
-- =====================================================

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

ORDER BY sales DESC;


-- =====================================================
-- QUESTION 08: Common Table Expression
-- Identify customers who spent more than $5,000
-- =====================================================

WITH customer_summary AS (

    SELECT
        customer_id,
        SUM(sales) AS total_spending,
        SUM(profit) AS total_profit,
        COUNT(DISTINCT order_id) AS total_orders

    FROM warehouse.fact_sales
    GROUP BY customer_id

)

SELECT
    customer_id,
    ROUND(total_spending, 2) AS total_spending,
    ROUND(total_profit, 2) AS total_profit,
    total_orders

FROM customer_summary

WHERE total_spending > 5000

ORDER BY total_spending DESC;


-- =====================================================
-- QUESTION 09: Window function
-- Rank products according to total profit
-- =====================================================

WITH product_summary AS (

    SELECT
        product_key,
        SUM(sales) AS total_revenue,
        SUM(profit) AS total_profit

    FROM warehouse.fact_sales
    GROUP BY product_key

)

SELECT
    p.product_name,

    ROUND(ps.total_revenue, 2) AS total_revenue,

    ROUND(ps.total_profit, 2) AS total_profit,

    RANK() OVER (
        ORDER BY ps.total_profit DESC
    ) AS profit_rank

FROM product_summary ps

INNER JOIN warehouse.dim_product p
    ON ps.product_key = p.product_key

ORDER BY profit_rank, ps.product_key;


-- =====================================================
-- QUESTION 10: Business performance analysis
-- Calculate annual year-over-year revenue growth
-- =====================================================

WITH annual_sales AS (

    SELECT
        d.year,

        SUM(f.sales) AS revenue,

        SUM(f.profit) AS profit

    FROM warehouse.fact_sales f

    INNER JOIN warehouse.dim_date d
        ON f.order_date_key = d.date_key

    GROUP BY d.year

),

annual_comparison AS (

    SELECT
        year,
        revenue,
        profit,

        LAG(revenue) OVER (
            ORDER BY year
        ) AS previous_year_revenue,

        LAG(profit) OVER (
            ORDER BY year
        ) AS previous_year_profit

    FROM annual_sales

)

SELECT
    year,

    ROUND(revenue, 2) AS annual_revenue,

    ROUND(profit, 2) AS annual_profit,

    ROUND(previous_year_revenue, 2)
        AS previous_year_revenue,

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

FROM annual_comparison

ORDER BY year;


-- =====================================================
-- END OF RETAILLENS SQL TECHNICAL ASSESSMENT
-- =====================================================

\echo 'SQL TECHNICAL ASSESSMENT COMPLETED'
