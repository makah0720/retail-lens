
-- =====================================================
-- RETAILLENS: SQL WINDOW FUNCTION ANALYSIS
-- Author: Makaita Leslie Mugadza
-- =====================================================


-- QUERY 01: Rank products by revenue
-- Compare ROW_NUMBER, RANK and DENSE_RANK

WITH product_summary AS (
    SELECT
        p.product_key,
        p.product_name,
        SUM(f.sales) AS revenue,
        SUM(f.profit) AS profit

    FROM warehouse.fact_sales f

    JOIN warehouse.dim_product p
        ON f.product_key = p.product_key

    GROUP BY p.product_key, p.product_name
)

SELECT
    product_name,
    ROUND(revenue, 2) AS revenue,
    ROUND(profit, 2) AS profit,

    ROW_NUMBER() OVER (
        ORDER BY revenue DESC, product_key
    ) AS row_number,

    RANK() OVER (
        ORDER BY revenue DESC
    ) AS revenue_rank,

    DENSE_RANK() OVER (
        ORDER BY revenue DESC
    ) AS dense_revenue_rank

FROM product_summary

ORDER BY revenue DESC, product_key
LIMIT 20;


-- QUERY 02: Top five products in each category

WITH product_summary AS (
    SELECT
        p.product_key,
        p.product_name,
        p.category,
        SUM(f.sales) AS revenue,
        SUM(f.profit) AS profit

    FROM warehouse.fact_sales f

    JOIN warehouse.dim_product p
        ON f.product_key = p.product_key

    GROUP BY
        p.product_key,
        p.product_name,
        p.category
),

ranked_products AS (
    SELECT
        *,

        ROW_NUMBER() OVER (
            PARTITION BY category
            ORDER BY profit DESC, product_key
        ) AS category_rank

    FROM product_summary
)

SELECT
    category,
    product_name,
    ROUND(revenue, 2) AS revenue,
    ROUND(profit, 2) AS profit,
    category_rank

FROM ranked_products

WHERE category_rank <= 5

ORDER BY category, category_rank;


-- QUERY 03: Rank customers by total spending

WITH customer_summary AS (
    SELECT
        customer_id,
        SUM(sales) AS total_spending,
        SUM(profit) AS total_profit

    FROM warehouse.fact_sales
    GROUP BY customer_id
)

SELECT
    customer_id,
    ROUND(total_spending, 2) AS total_spending,
    ROUND(total_profit, 2) AS total_profit,

    RANK() OVER (
        ORDER BY total_spending DESC
    ) AS customer_rank

FROM customer_summary

ORDER BY total_spending DESC, customer_id
LIMIT 20;


-- QUERY 04: Annual year-over-year revenue growth

WITH annual_sales AS (
    SELECT
        d.year,
        SUM(f.sales) AS revenue,
        SUM(f.profit) AS profit

    FROM warehouse.fact_sales f

    JOIN warehouse.dim_date d
        ON f.order_date_key = d.date_key

    GROUP BY d.year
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

    FROM annual_sales
)

SELECT
    year,
    ROUND(revenue, 2) AS revenue,
    ROUND(profit, 2) AS profit,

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


-- QUERY 05: Monthly revenue growth

WITH monthly_sales AS (
    SELECT
        d.year,
        d.month,
        SUM(f.sales) AS revenue

    FROM warehouse.fact_sales f

    JOIN warehouse.dim_date d
        ON f.order_date_key = d.date_key

    GROUP BY d.year, d.month
),

monthly_comparison AS (
    SELECT
        *,

        LAG(revenue) OVER (
            ORDER BY year, month
        ) AS previous_month_revenue

    FROM monthly_sales
)

SELECT
    year,
    month,
    ROUND(revenue, 2) AS revenue,

    ROUND(previous_month_revenue, 2)
        AS previous_month_revenue,

    ROUND(
        (revenue - previous_month_revenue)
        / NULLIF(previous_month_revenue, 0) * 100,
        2
    ) AS monthly_growth_pct

FROM monthly_comparison

ORDER BY year, month;


-- QUERY 06: Cumulative monthly revenue and profit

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
)

SELECT
    year,
    month,
    ROUND(revenue, 2) AS monthly_revenue,

    ROUND(
        SUM(revenue) OVER (
            ORDER BY year, month
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ), 2
    ) AS cumulative_revenue,

    ROUND(
        SUM(profit) OVER (
            ORDER BY year, month
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ), 2
    ) AS cumulative_profit

FROM monthly_sales

ORDER BY year, month;


-- QUERY 07: Three-month moving average

WITH monthly_sales AS (
    SELECT
        d.year,
        d.month,
        SUM(f.sales) AS revenue

    FROM warehouse.fact_sales f

    JOIN warehouse.dim_date d
        ON f.order_date_key = d.date_key

    GROUP BY d.year, d.month
)

SELECT
    year,
    month,
    ROUND(revenue, 2) AS monthly_revenue,

    ROUND(
        AVG(revenue) OVER (
            ORDER BY year, month
            ROWS BETWEEN 2 PRECEDING
            AND CURRENT ROW
        ), 2
    ) AS three_month_moving_average

FROM monthly_sales

ORDER BY year, month;


-- QUERY 08: Compare revenue with next observed month

WITH monthly_sales AS (
    SELECT
        d.year,
        d.month,
        SUM(f.sales) AS revenue

    FROM warehouse.fact_sales f

    JOIN warehouse.dim_date d
        ON f.order_date_key = d.date_key

    GROUP BY d.year, d.month
)

SELECT
    year,
    month,
    ROUND(revenue, 2) AS current_revenue,

    ROUND(
        LEAD(revenue) OVER (
            ORDER BY year, month
        ), 2
    ) AS next_month_revenue

FROM monthly_sales

ORDER BY year, month;


-- QUERY 09: Regional revenue contribution

WITH regional_summary AS (
    SELECT
        g.region,
        SUM(f.sales) AS revenue,
        SUM(f.profit) AS profit

    FROM warehouse.fact_sales f

    JOIN warehouse.dim_geography g
        ON f.geography_id = g.geography_id

    GROUP BY g.region
)

SELECT
    region,
    ROUND(revenue, 2) AS revenue,
    ROUND(profit, 2) AS profit,

    ROUND(
        revenue /
        NULLIF(SUM(revenue) OVER (), 0) * 100,
        2
    ) AS revenue_share_pct,

    RANK() OVER (
        ORDER BY profit DESC
    ) AS profitability_rank

FROM regional_summary

ORDER BY revenue DESC;


-- QUERY 10: Product Pareto analysis

WITH product_summary AS (
    SELECT
        product_key,
        SUM(sales) AS revenue

    FROM warehouse.fact_sales
    GROUP BY product_key
),

product_contribution AS (
    SELECT
        *,

        ROW_NUMBER() OVER (
            ORDER BY revenue DESC, product_key
        ) AS product_rank,

        SUM(revenue) OVER () AS total_revenue,

        SUM(revenue) OVER (
            ORDER BY revenue DESC, product_key
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ) AS cumulative_revenue

    FROM product_summary
)

SELECT
    product_rank,
    product_key,
    ROUND(revenue, 2) AS revenue,

    ROUND(
        cumulative_revenue /
        NULLIF(total_revenue, 0) * 100,
        2
    ) AS cumulative_revenue_pct

FROM product_contribution

ORDER BY product_rank
LIMIT 30;


-- QUERY 11: Customer spending quartiles

WITH customer_summary AS (
    SELECT
        customer_id,
        SUM(sales) AS spending,
        SUM(profit) AS profit

    FROM warehouse.fact_sales
    GROUP BY customer_id
),

customer_quartiles AS (
    SELECT
        *,

        NTILE(4) OVER (
            ORDER BY spending DESC, customer_id
        ) AS spending_quartile

    FROM customer_summary
)

SELECT
    spending_quartile,

    CASE
        WHEN spending_quartile = 1
            THEN 'Highest Spending'
        WHEN spending_quartile = 2
            THEN 'Upper Middle'
        WHEN spending_quartile = 3
            THEN 'Lower Middle'
        ELSE 'Lowest Spending'
    END AS customer_group,

    COUNT(*) AS customers,

    ROUND(SUM(spending), 2) AS revenue,

    ROUND(SUM(profit), 2) AS profit,

    ROUND(AVG(spending), 2)
        AS average_customer_spending

FROM customer_quartiles

GROUP BY spending_quartile

ORDER BY spending_quartile;


-- QUERY 12: Final window function validation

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

running_totals AS (
    SELECT
        *,

        SUM(revenue) OVER (
            ORDER BY year, month
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ) AS cumulative_revenue,

        SUM(profit) OVER (
            ORDER BY year, month
            ROWS BETWEEN UNBOUNDED PRECEDING
            AND CURRENT ROW
        ) AS cumulative_profit

    FROM monthly_sales
),

final_month AS (
    SELECT *
    FROM running_totals
    ORDER BY year DESC, month DESC
    LIMIT 1
)

SELECT
    (SELECT COUNT(*) FROM monthly_sales)
        AS observed_months,

    ROUND(cumulative_revenue, 2)
        AS final_cumulative_revenue,

    ROUND(cumulative_profit, 2)
        AS final_cumulative_profit,

    cumulative_revenue = (
        SELECT SUM(sales)
        FROM warehouse.fact_sales
    ) AS revenue_reconciliation,

    cumulative_profit = (
        SELECT SUM(profit)
        FROM warehouse.fact_sales
    ) AS profit_reconciliation

FROM final_month;
