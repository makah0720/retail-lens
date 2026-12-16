
"""
RetailLens - Automated Database Quality Tests
Author: Makaita Leslie Mugadza

Validates warehouse integrity, financial accuracy,
business rules and analytical reporting views.
"""

import json
import subprocess
from decimal import Decimal

import pytest


# =====================================================
# 1. DATABASE CONFIGURATION
# =====================================================

CONTAINER_NAME = "retaillens-postgres"
DATABASE_NAME = "retaillens"
DATABASE_USER = "retaillens_user"


# =====================================================
# 2. DATABASE QUERY HELPER
# =====================================================

def query_database(sql):

    command = [
        "docker",
        "exec",
        CONTAINER_NAME,
        "psql",
        "-X",
        "-U",
        DATABASE_USER,
        "-d",
        DATABASE_NAME,
        "-t",
        "-A",
        "-v",
        "ON_ERROR_STOP=1",
        "-c",
        sql
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Database query failed:\n{result.stderr}"
        )

    return result.stdout.strip()


def get_integer(sql):
    return int(query_database(sql))


def get_decimal(sql):
    return Decimal(query_database(sql))


# =====================================================
# 3. DATABASE CONNECTIVITY
# =====================================================

def test_database_connection():

    assert query_database("SELECT 1;") == "1"


def test_database_name():

    assert query_database(
        "SELECT current_database();"
    ) == DATABASE_NAME


# =====================================================
# 4. WAREHOUSE RECORD COUNTS
# =====================================================

@pytest.mark.parametrize(
    "table_name, expected_count",
    [
        ("staging.orders", 10194),
        ("warehouse.fact_sales", 10194),
        ("warehouse.dim_customer", 804),
        ("warehouse.dim_product", 1894),
        ("warehouse.dim_geography", 655),
        ("warehouse.dim_date", 1464),
    ]
)
def test_table_record_counts(
    table_name,
    expected_count
):

    actual_count = get_integer(
        f"SELECT COUNT(*) FROM {table_name};"
    )

    assert actual_count == expected_count


# =====================================================
# 5. TRANSACTION UNIQUENESS
# =====================================================

def test_unique_transaction_rows():

    duplicates = get_integer("""
        SELECT COUNT(*) - COUNT(DISTINCT row_id)
        FROM warehouse.fact_sales;
    """)

    assert duplicates == 0


def test_unique_order_count():

    assert get_integer("""
        SELECT COUNT(DISTINCT order_id)
        FROM warehouse.fact_sales;
    """) == 5111


# =====================================================
# 6. REFERENTIAL INTEGRITY
# =====================================================

@pytest.mark.parametrize(
    "dimension, fact_key, dimension_key",
    [
        (
            "dim_customer",
            "customer_id",
            "customer_id"
        ),
        (
            "dim_product",
            "product_key",
            "product_key"
        ),
        (
            "dim_geography",
            "geography_id",
            "geography_id"
        ),
        (
            "dim_date",
            "order_date_key",
            "date_key"
        ),
        (
            "dim_date",
            "ship_date_key",
            "date_key"
        ),
    ]
)
def test_foreign_key_integrity(
    dimension,
    fact_key,
    dimension_key
):

    missing_records = get_integer(f"""
        SELECT COUNT(*)

        FROM warehouse.fact_sales f

        LEFT JOIN warehouse.{dimension} d
            ON f.{fact_key} = d.{dimension_key}

        WHERE d.{dimension_key} IS NULL;
    """)

    assert missing_records == 0


# =====================================================
# 7. FINANCIAL ACCURACY
# =====================================================

def test_total_revenue():

    revenue = get_decimal("""
        SELECT ROUND(SUM(sales), 2)
        FROM warehouse.fact_sales;
    """)

    assert revenue == Decimal("2326534.35")


def test_total_profit():

    profit = get_decimal("""
        SELECT ROUND(SUM(profit), 2)
        FROM warehouse.fact_sales;
    """)

    assert profit == Decimal("292296.81")


def test_total_quantity():

    quantity = get_integer("""
        SELECT SUM(quantity)
        FROM warehouse.fact_sales;
    """)

    assert quantity == 38654


def test_profit_margin():

    margin = get_decimal("""
        SELECT ROUND(
            SUM(profit) /
            NULLIF(SUM(sales), 0) * 100,
            2
        )
        FROM warehouse.fact_sales;
    """)

    assert margin == Decimal("12.56")


# =====================================================
# 8. BUSINESS RULE VALIDATION
# =====================================================

@pytest.mark.parametrize(
    "invalid_condition",
    [
        "sales IS NULL OR sales <= 0",
        "quantity IS NULL OR quantity <= 0",
        "discount IS NULL OR discount < 0 OR discount > 1",
        "shipping_days IS NULL OR shipping_days < 0",
    ]
)
def test_business_rules(invalid_condition):

    invalid_records = get_integer(f"""
        SELECT COUNT(*)
        FROM warehouse.fact_sales
        WHERE {invalid_condition};
    """)

    assert invalid_records == 0


def test_returned_orders():

    returned_orders = get_integer("""
        SELECT COUNT(DISTINCT order_id)
        FROM warehouse.fact_sales
        WHERE is_returned = TRUE;
    """)

    assert returned_orders == 296


def test_return_rate():

    return_rate = get_decimal("""
        SELECT ROUND(return_rate_pct, 2)
        FROM analytics.vw_executive_kpis;
    """)

    assert return_rate == Decimal("5.79")


def test_slow_shipping_orders():

    slow_orders = get_integer("""
        SELECT COUNT(*)
        FROM analytics.vw_order_performance
        WHERE shipping_days > 5;
    """)

    assert slow_orders == 912


# =====================================================
# 9. ANALYTICAL VIEW VALIDATION
# =====================================================

def test_analytics_view_count():

    view_count = get_integer("""
        SELECT COUNT(*)
        FROM information_schema.views
        WHERE table_schema = 'analytics';
    """)

    assert view_count == 12


@pytest.mark.parametrize(
    "view_name, expected_count",
    [
        ("vw_sales_detail", 10194),
        ("vw_executive_kpis", 1),
        ("vw_monthly_sales", 48),
        ("vw_annual_sales", 4),
        ("vw_product_performance", 1894),
        ("vw_customer_performance", 804),
        ("vw_order_performance", 5111),
        ("vw_customer_rfm", 804),
    ]
)
def test_analytical_view_records(
    view_name,
    expected_count
):

    actual_count = get_integer(f"""
        SELECT COUNT(*)
        FROM analytics.{view_name};
    """)

    assert actual_count == expected_count


# =====================================================
# 10. PRODUCT PROFITABILITY VALIDATION
# =====================================================

@pytest.mark.parametrize(
    "profit_status, expected_count",
    [
        ("Profitable", 1584),
        ("Loss Making", 304),
        ("Break Even", 6),
    ]
)
def test_product_profitability(
    profit_status,
    expected_count
):

    actual_count = get_integer(f"""
        SELECT COUNT(*)
        FROM analytics.vw_product_performance
        WHERE profit_status = '{profit_status}';
    """)

    assert actual_count == expected_count


# =====================================================
# 11. CROSS-VIEW FINANCIAL RECONCILIATION
# =====================================================

def test_cross_view_financial_reconciliation():

    result = query_database("""
        WITH totals AS (

            SELECT
                SUM(sales) AS revenue,
                SUM(profit) AS profit

            FROM warehouse.fact_sales

        )

        SELECT json_build_object(

            'product_revenue',

            t.revenue = (
                SELECT SUM(revenue)
                FROM analytics.vw_product_performance
            ),

            'product_profit',

            t.profit = (
                SELECT SUM(profit)
                FROM analytics.vw_product_performance
            ),

            'customer_revenue',

            t.revenue = (
                SELECT SUM(total_spending)
                FROM analytics.vw_customer_performance
            ),

            'monthly_revenue',

            t.revenue = (
                SELECT SUM(revenue)
                FROM analytics.vw_monthly_sales
            ),

            'order_revenue',

            t.revenue = (
                SELECT SUM(order_revenue)
                FROM analytics.vw_order_performance
            ),

            'order_profit',

            t.profit = (
                SELECT SUM(order_profit)
                FROM analytics.vw_order_performance
            )

        )

        FROM totals t;
    """)

    checks = json.loads(result)

    assert all(
        value is True
        for value in checks.values()
    ), checks


# =====================================================
# 12. DATABASE INDEX VALIDATION
# =====================================================

def test_database_indexes():

    result = query_database("""
        SELECT COALESCE(
            json_agg(indexname),
            '[]'::json
        )
        FROM pg_indexes
        WHERE schemaname = 'warehouse'
        AND tablename = 'fact_sales';
    """)

    existing_indexes = set(json.loads(result))

    expected_indexes = {
        "idx_fact_sales_order_id",
        "idx_fact_sales_customer_id",
        "idx_fact_sales_product_key",
        "idx_fact_sales_geography_id",
        "idx_fact_sales_order_date",
        "idx_fact_sales_ship_date",
        "idx_fact_sales_customer_date",
        "idx_fact_sales_returned_orders",
        "idx_fact_sales_loss_making",
    }

    missing_indexes = (
        expected_indexes - existing_indexes
    )

    assert not missing_indexes, missing_indexes
