
-- =====================================================
-- RETAILLENS: INDEXING AND QUERY OPTIMISATION
-- Author: Makaita Leslie Mugadza
-- =====================================================

\pset pager off

-- =====================================================
-- SECTION 1: INSPECT EXISTING INDEXES
-- =====================================================

\echo 'SECTION 1: EXISTING INDEXES'

SELECT
    schemaname,
    tablename,
    indexname,
    indexdef

FROM pg_indexes

WHERE schemaname = 'warehouse'

ORDER BY tablename, indexname;


-- =====================================================
-- SECTION 2: BASELINE QUERY PERFORMANCE
-- =====================================================

-- Update PostgreSQL planner statistics.

ANALYZE warehouse.fact_sales;

\echo 'BASELINE 1: CUSTOMER LOOKUP'

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM warehouse.fact_sales
WHERE customer_id = 'TC-20980';


\echo 'BASELINE 2: DATE RANGE LOOKUP'

EXPLAIN (ANALYZE, BUFFERS)
SELECT
    SUM(sales),
    SUM(profit)

FROM warehouse.fact_sales

WHERE order_date_key
    BETWEEN 20261101 AND 20261107;


\echo 'BASELINE 3: PRODUCT LOOKUP'

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM warehouse.fact_sales

WHERE product_key = (
    SELECT product_key
    FROM warehouse.dim_product
    ORDER BY product_key
    LIMIT 1
);


\echo 'BASELINE 4: RETURNED ORDERS'

EXPLAIN (ANALYZE, BUFFERS)
SELECT
    COUNT(DISTINCT order_id),
    SUM(sales)

FROM warehouse.fact_sales

WHERE is_returned = TRUE;


-- =====================================================
-- SECTION 3: CREATE DATABASE INDEXES
-- =====================================================

\echo 'SECTION 3: CREATING INDEXES'

BEGIN;


-- Index 1: Order lookups

CREATE INDEX IF NOT EXISTS idx_fact_sales_order_id

ON warehouse.fact_sales (order_id);


-- Index 2: Customer lookups

CREATE INDEX IF NOT EXISTS idx_fact_sales_customer_id

ON warehouse.fact_sales (customer_id);


-- Index 3: Product lookups

CREATE INDEX IF NOT EXISTS idx_fact_sales_product_key

ON warehouse.fact_sales (product_key);


-- Index 4: Geography lookups

CREATE INDEX IF NOT EXISTS idx_fact_sales_geography_id

ON warehouse.fact_sales (geography_id);


-- Index 5: Order date filtering

CREATE INDEX IF NOT EXISTS idx_fact_sales_order_date

ON warehouse.fact_sales (order_date_key);


-- Index 6: Shipping date filtering

CREATE INDEX IF NOT EXISTS idx_fact_sales_ship_date

ON warehouse.fact_sales (ship_date_key);


-- Index 7: Composite customer and date index

CREATE INDEX IF NOT EXISTS idx_fact_sales_customer_date

ON warehouse.fact_sales (
    customer_id,
    order_date_key
);


-- Index 8: Partial index for returned orders

CREATE INDEX IF NOT EXISTS idx_fact_sales_returned_orders

ON warehouse.fact_sales (order_id)

WHERE is_returned = TRUE;


-- Index 9: Partial index for loss-making transactions

CREATE INDEX IF NOT EXISTS idx_fact_sales_loss_making

ON warehouse.fact_sales (profit)

WHERE profit < 0;


COMMIT;


-- =====================================================
-- SECTION 4: UPDATE DATABASE STATISTICS
-- =====================================================

\echo 'SECTION 4: UPDATING PLANNER STATISTICS'

ANALYZE warehouse.fact_sales;

ANALYZE warehouse.dim_customer;

ANALYZE warehouse.dim_product;

ANALYZE warehouse.dim_geography;

ANALYZE warehouse.dim_date;


-- =====================================================
-- SECTION 5: PERFORMANCE AFTER INDEXING
-- =====================================================

\echo 'AFTER INDEXING 1: CUSTOMER LOOKUP'

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM warehouse.fact_sales
WHERE customer_id = 'TC-20980';


\echo 'AFTER INDEXING 2: DATE RANGE LOOKUP'

EXPLAIN (ANALYZE, BUFFERS)
SELECT
    SUM(sales),
    SUM(profit)

FROM warehouse.fact_sales

WHERE order_date_key
    BETWEEN 20261101 AND 20261107;


\echo 'AFTER INDEXING 3: PRODUCT LOOKUP'

EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM warehouse.fact_sales

WHERE product_key = (
    SELECT product_key
    FROM warehouse.dim_product
    ORDER BY product_key
    LIMIT 1
);


\echo 'AFTER INDEXING 4: RETURNED ORDERS'

EXPLAIN (ANALYZE, BUFFERS)
SELECT
    COUNT(DISTINCT order_id),
    SUM(sales)

FROM warehouse.fact_sales

WHERE is_returned = TRUE;


-- =====================================================
-- SECTION 6: COMPOSITE INDEX DEMONSTRATION
-- =====================================================

\echo 'SECTION 6: COMPOSITE INDEX'

EXPLAIN (ANALYZE, BUFFERS)

SELECT
    order_id,
    sales,
    profit,
    order_date_key

FROM warehouse.fact_sales

WHERE customer_id = 'TC-20980'

AND order_date_key
    BETWEEN 20230101 AND 20261231

ORDER BY order_date_key;


-- =====================================================
-- SECTION 7: PARTIAL INDEX DEMONSTRATION
-- =====================================================

\echo 'SECTION 7: PARTIAL INDEX'

EXPLAIN (ANALYZE, BUFFERS)

SELECT
    row_id,
    order_id,
    sales,
    profit

FROM warehouse.fact_sales

WHERE profit < 0

ORDER BY profit ASC

LIMIT 20;


-- =====================================================
-- SECTION 8: INDEX STORAGE AND USAGE
-- =====================================================

\echo 'SECTION 8: INDEX STORAGE'

SELECT
    indexname,

    pg_size_pretty(
        pg_relation_size(
            ('warehouse.' || indexname)::regclass
        )
    ) AS index_size

FROM pg_indexes

WHERE schemaname = 'warehouse'
AND tablename = 'fact_sales'

ORDER BY indexname;


\echo 'TABLE AND INDEX STORAGE SUMMARY'

SELECT

    pg_size_pretty(
        pg_relation_size(
            'warehouse.fact_sales'
        )
    ) AS table_size,

    pg_size_pretty(
        pg_indexes_size(
            'warehouse.fact_sales'
        )
    ) AS total_index_size,

    pg_size_pretty(
        pg_total_relation_size(
            'warehouse.fact_sales'
        )
    ) AS total_storage;


-- =====================================================
-- SECTION 9: INDEX USAGE STATISTICS
-- =====================================================

\echo 'SECTION 9: INDEX USAGE STATISTICS'

SELECT
    indexrelname AS index_name,

    idx_scan AS index_scans,

    idx_tup_read AS index_tuples_read,

    idx_tup_fetch AS table_tuples_fetched

FROM pg_stat_user_indexes

WHERE schemaname = 'warehouse'

AND relname = 'fact_sales'

ORDER BY idx_scan DESC, indexrelname;


-- =====================================================
-- SECTION 10: FINAL DATABASE VALIDATION
-- =====================================================

\echo 'SECTION 10: FINAL VALIDATION'

WITH totals AS (

    SELECT
        COUNT(*) AS transaction_lines,

        COUNT(DISTINCT order_id)
            AS total_orders,

        SUM(sales) AS revenue,

        SUM(profit) AS profit

    FROM warehouse.fact_sales

)

SELECT
    transaction_lines,

    total_orders,

    ROUND(revenue, 2) AS total_revenue,

    ROUND(profit, 2) AS total_profit,

    (
        SELECT COUNT(*)

        FROM pg_indexes

        WHERE schemaname = 'warehouse'

        AND tablename = 'fact_sales'

    ) AS fact_table_indexes,

    transaction_lines = 10194
        AS row_count_passed,

    ABS(revenue - 2326534.3543) <= 0.01
        AS revenue_check_passed,

    ABS(profit - 292296.8146) <= 0.01
        AS profit_check_passed

FROM totals;


\echo 'INDEXING AND OPTIMISATION COMPLETED'
