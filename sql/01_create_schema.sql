
-- =====================================================
-- RETAILLENS DATABASE SCHEMA
-- Author: Makaita Leslie Mugadza
-- Database: PostgreSQL
-- =====================================================

BEGIN;

-- =====================================================
-- 1. CREATE DATABASE SCHEMAS
-- =====================================================

CREATE SCHEMA IF NOT EXISTS staging;

CREATE SCHEMA IF NOT EXISTS warehouse;

CREATE SCHEMA IF NOT EXISTS analytics;

-- =====================================================
-- 2. STAGING TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS staging.orders (

    row_id INTEGER PRIMARY KEY,
    order_id TEXT NOT NULL,

    order_date DATE NOT NULL,
    ship_date DATE NOT NULL,

    ship_mode TEXT NOT NULL,

    customer_id TEXT NOT NULL,
    customer_name TEXT NOT NULL,
    segment TEXT NOT NULL,

    country_region TEXT NOT NULL,
    city TEXT NOT NULL,
    state_province TEXT NOT NULL,
    postal_code TEXT,
    region TEXT NOT NULL,

    product_id TEXT NOT NULL,
    product_key TEXT NOT NULL,
    product_name TEXT NOT NULL,

    category TEXT NOT NULL,
    sub_category TEXT NOT NULL,

    sales NUMERIC(18, 6) NOT NULL,
    quantity INTEGER NOT NULL,
    discount NUMERIC(8, 6) NOT NULL,
    profit NUMERIC(18, 6) NOT NULL,

    shipping_days INTEGER NOT NULL,
    is_returned BOOLEAN NOT NULL

);

-- =====================================================
-- 3. CUSTOMER DIMENSION
-- =====================================================

CREATE TABLE IF NOT EXISTS warehouse.dim_customer (

    customer_id TEXT PRIMARY KEY,
    customer_name TEXT NOT NULL,
    segment TEXT NOT NULL

);

-- =====================================================
-- 4. PRODUCT DIMENSION
-- =====================================================

CREATE TABLE IF NOT EXISTS warehouse.dim_product (

    product_key TEXT PRIMARY KEY,
    product_id TEXT NOT NULL,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    sub_category TEXT NOT NULL

);

-- =====================================================
-- 5. GEOGRAPHY DIMENSION
-- =====================================================

CREATE TABLE IF NOT EXISTS warehouse.dim_geography (

    geography_id INTEGER
        GENERATED ALWAYS AS IDENTITY
        PRIMARY KEY,

    country_region TEXT NOT NULL,
    region TEXT NOT NULL,
    state_province TEXT NOT NULL,
    city TEXT NOT NULL,
    postal_code TEXT NOT NULL DEFAULT '',

    CONSTRAINT uq_geography UNIQUE (
        country_region,
        region,
        state_province,
        city,
        postal_code
    )

);

-- =====================================================
-- 6. DATE DIMENSION
-- =====================================================

CREATE TABLE IF NOT EXISTS warehouse.dim_date (

    date_key INTEGER PRIMARY KEY,

    full_date DATE NOT NULL UNIQUE,

    year INTEGER NOT NULL,

    quarter INTEGER NOT NULL
        CHECK (quarter BETWEEN 1 AND 4),

    month INTEGER NOT NULL
        CHECK (month BETWEEN 1 AND 12),

    month_name TEXT NOT NULL,

    day_of_month INTEGER NOT NULL
        CHECK (day_of_month BETWEEN 1 AND 31),

    day_of_week INTEGER NOT NULL
        CHECK (day_of_week BETWEEN 1 AND 7),

    day_name TEXT NOT NULL,

    is_weekend BOOLEAN NOT NULL

);

-- =====================================================
-- 7. SALES FACT TABLE
-- =====================================================

CREATE TABLE IF NOT EXISTS warehouse.fact_sales (

    row_id INTEGER PRIMARY KEY,

    order_id TEXT NOT NULL,

    customer_id TEXT NOT NULL,

    product_key TEXT NOT NULL,

    geography_id INTEGER NOT NULL,

    order_date_key INTEGER NOT NULL,

    ship_date_key INTEGER NOT NULL,

    ship_mode TEXT NOT NULL,

    sales NUMERIC(18, 6) NOT NULL
        CHECK (sales > 0),

    quantity INTEGER NOT NULL
        CHECK (quantity > 0),

    discount NUMERIC(8, 6) NOT NULL
        CHECK (discount BETWEEN 0 AND 1),

    profit NUMERIC(18, 6) NOT NULL,

    shipping_days INTEGER NOT NULL
        CHECK (shipping_days >= 0),

    is_returned BOOLEAN NOT NULL,

    -- Automatically calculated features

    estimated_cost NUMERIC(18, 6)
        GENERATED ALWAYS AS (
            sales - profit
        ) STORED,

    profit_margin_pct NUMERIC(24, 8)
        GENERATED ALWAYS AS (
            profit / NULLIF(sales, 0) * 100
        ) STORED,

    is_loss_making BOOLEAN
        GENERATED ALWAYS AS (
            profit < 0
        ) STORED,

    is_discounted BOOLEAN
        GENERATED ALWAYS AS (
            discount > 0
        ) STORED,

    -- Foreign key relationships

    CONSTRAINT fk_customer
        FOREIGN KEY (customer_id)
        REFERENCES warehouse.dim_customer(customer_id),

    CONSTRAINT fk_product
        FOREIGN KEY (product_key)
        REFERENCES warehouse.dim_product(product_key),

    CONSTRAINT fk_geography
        FOREIGN KEY (geography_id)
        REFERENCES warehouse.dim_geography(geography_id),

    CONSTRAINT fk_order_date
        FOREIGN KEY (order_date_key)
        REFERENCES warehouse.dim_date(date_key),

    CONSTRAINT fk_ship_date
        FOREIGN KEY (ship_date_key)
        REFERENCES warehouse.dim_date(date_key),

    CONSTRAINT chk_shipping_date
        CHECK (ship_date_key >= order_date_key)

);

COMMIT;

-- =====================================================
-- 8. VERIFY CREATED TABLES
-- =====================================================

SELECT
    table_schema,
    table_name
FROM information_schema.tables
WHERE table_schema IN (
    'staging',
    'warehouse',
    'analytics'
)
AND table_type = 'BASE TABLE'
ORDER BY
    table_schema,
    table_name;
