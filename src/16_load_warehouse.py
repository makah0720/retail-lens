
from pathlib import Path
from decimal import Decimal
from datetime import datetime
from importlib import import_module
from io import StringIO
import csv
import json
import time

# ======================================================
# 1. PROJECT CONFIGURATION
# ======================================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    BASE_DIR / "data/processed/orders_enriched.csv"
)

REPORT_DIR = BASE_DIR / "reports/database"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Reuse our existing secure database connection.

get_connection = import_module(
    "15_database_connection"
).get_connection

EXPECTED_ROWS = 10194
EXPECTED_CUSTOMERS = 804
EXPECTED_PRODUCTS = 1894
EXPECTED_ORDERS = 5111
EXPECTED_RETURNS = 296
EXPECTED_QUANTITY = 38654

EXPECTED_REVENUE = Decimal("2326534.3543")
EXPECTED_PROFIT = Decimal("292296.8146")

TOLERANCE = Decimal("0.01")

REQUIRED_COLUMNS = [
    "row_id",
    "order_id",
    "order_date",
    "ship_date",
    "ship_mode",
    "customer_id",
    "customer_name",
    "segment",
    "country_region",
    "city",
    "state_province",
    "postal_code",
    "region",
    "product_id",
    "product_key",
    "product_name",
    "category",
    "sub_category",
    "sales",
    "quantity",
    "discount",
    "profit",
    "shipping_days",
    "is_returned"
]

# ======================================================
# 2. VALIDATION HELPERS
# ======================================================

def require(condition, message):

    if not condition:
        raise ValueError(message)


def check_money(actual, expected, label):

    require(
        abs(actual - expected) <= TOLERANCE,
        f"{label} reconciliation failed: "
        f"{actual} != {expected}"
    )


def parse_boolean(value):

    value = str(value).strip().lower()

    if value in ["true", "1", "yes", "1.0"]:
        return True

    if value in ["false", "0", "no", "0.0"]:
        return False

    raise ValueError(
        f"Invalid Boolean value: {value}"
    )


def parse_date(value):

    return datetime.fromisoformat(
        value.strip()
    ).date()


# ======================================================
# 3. EXTRACT AND PREPARE CSV DATA
# ======================================================

def extract_data():

    print("\n[1] EXTRACTING SOURCE DATA")

    require(
        DATA_FILE.exists(),
        f"Source file not found: {DATA_FILE}"
    )

    rows = []

    with DATA_FILE.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        missing_columns = [
            column
            for column in REQUIRED_COLUMNS
            if column not in (reader.fieldnames or [])
        ]

        require(
            not missing_columns,
            f"Missing CSV columns: {missing_columns}"
        )

        for record in reader:

            try:

                row = []

                for column in REQUIRED_COLUMNS:

                    value = record[column]

                    require(
                        value is not None,
                        f"Missing field: {column}"
                    )

                    value = value.strip()

                    if column != "postal_code":
                        require(
                            value != "",
                            f"Empty field: {column}"
                        )

                    if column in [
                        "row_id",
                        "quantity",
                        "shipping_days"
                    ]:

                        value = int(value)

                    elif column in [
                        "sales",
                        "profit",
                        "discount"
                    ]:

                        value = Decimal(value)

                        require(
                            value.is_finite(),
                            f"Invalid number: {column}"
                        )

                    elif column in [
                        "order_date",
                        "ship_date"
                    ]:

                        value = parse_date(value)

                    elif column == "is_returned":

                        value = parse_boolean(value)

                    row.append(value)

                rows.append(tuple(row))

            except Exception as error:

                raise ValueError(
                    f"CSV line {reader.line_num}: "
                    f"{error}"
                ) from error

    require(
        len(rows) == EXPECTED_ROWS,
        "Unexpected source record count"
    )

    positions = {
        name: index
        for index, name in enumerate(REQUIRED_COLUMNS)
    }

    unique_ids = {
        row[positions["row_id"]]
        for row in rows
    }

    require(
        len(unique_ids) == len(rows),
        "Duplicate row IDs detected"
    )

    revenue = sum(
        (row[positions["sales"]] for row in rows),
        Decimal("0")
    )

    profit = sum(
        (row[positions["profit"]] for row in rows),
        Decimal("0")
    )

    quantity = sum(
        row[positions["quantity"]]
        for row in rows
    )

    require(
        quantity == EXPECTED_QUANTITY,
        "Unexpected source quantity"
    )

    check_money(
        revenue,
        EXPECTED_REVENUE,
        "Source revenue"
    )

    check_money(
        profit,
        EXPECTED_PROFIT,
        "Source profit"
    )

    print("Source rows:", len(rows))
    print("Source revenue:", f"${revenue:,.2f}")
    print("Source profit:", f"${profit:,.2f}")
    print("Source quantity:", quantity)

    print("Source validation: PASSED")

    return rows


# ======================================================
# 4. LOAD STAGING TABLE
# ======================================================

def load_staging(cursor, rows):

    print("\n[2] LOADING STAGING TABLE")

    # Full refresh of RetailLens tables only.
    # All operations remain in one transaction.

    cursor.execute("""
        TRUNCATE TABLE
            warehouse.fact_sales,
            warehouse.dim_customer,
            warehouse.dim_product,
            warehouse.dim_geography,
            warehouse.dim_date,
            staging.orders
        RESTART IDENTITY;
    """)

    columns = ", ".join(REQUIRED_COLUMNS)

    placeholders = ", ".join(
        ["%s"] * len(REQUIRED_COLUMNS)
    )

    query = f"""
        INSERT INTO staging.orders ({columns})
        VALUES ({placeholders});
    """

    batch_size = 1000

    for start in range(0, len(rows), batch_size):

        batch = rows[start:start + batch_size]

        cursor.executemany(query, batch)

        loaded = min(
            start + batch_size,
            len(rows)
        )

        print(
            f"Staging progress: "
            f"{loaded:,}/{len(rows):,}"
        )

    cursor.execute("""
        SELECT
            COUNT(*),
            SUM(sales),
            SUM(profit),
            SUM(quantity)
        FROM staging.orders;
    """)

    count, revenue, profit, quantity = (
        cursor.fetchone()
    )

    require(
        count == EXPECTED_ROWS,
        "Staging row count mismatch"
    )

    require(
        quantity == EXPECTED_QUANTITY,
        "Staging quantity mismatch"
    )

    check_money(
        revenue,
        EXPECTED_REVENUE,
        "Staging revenue"
    )

    check_money(
        profit,
        EXPECTED_PROFIT,
        "Staging profit"
    )

    print("Staging validation: PASSED")


# ======================================================
# 5. CREATE CUSTOMER DIMENSION
# ======================================================

def load_customers(cursor):

    print("\n[3] LOADING CUSTOMER DIMENSION")

    # Select the most recent observed customer
    # attributes. Row ID provides a deterministic
    # tie-breaker when dates are equal.

    cursor.execute("""
        INSERT INTO warehouse.dim_customer (
            customer_id,
            customer_name,
            segment
        )
        SELECT DISTINCT ON (customer_id)
            customer_id,
            customer_name,
            segment
        FROM staging.orders
        ORDER BY
            customer_id,
            order_date DESC,
            row_id DESC;
    """)

    cursor.execute("""
        SELECT COUNT(*)
        FROM warehouse.dim_customer;
    """)

    count = cursor.fetchone()[0]

    require(
        count == EXPECTED_CUSTOMERS,
        "Customer dimension count mismatch"
    )

    print("Customers loaded:", count)


# ======================================================
# 6. CREATE PRODUCT DIMENSION
# ======================================================

def load_products(cursor):

    print("\n[4] LOADING PRODUCT DIMENSION")

    # Check that each analytical product key
    # has exactly one set of product attributes.

    cursor.execute("""
        SELECT product_key
        FROM staging.orders
        GROUP BY product_key
        HAVING COUNT(
            DISTINCT (
                product_id,
                product_name,
                category,
                sub_category
            )
        ) > 1;
    """)

    conflicts = cursor.fetchall()

    require(
        len(conflicts) == 0,
        f"Conflicting product keys: {len(conflicts)}"
    )

    cursor.execute("""
        INSERT INTO warehouse.dim_product (
            product_key,
            product_id,
            product_name,
            category,
            sub_category
        )
        SELECT DISTINCT
            product_key,
            product_id,
            product_name,
            category,
            sub_category
        FROM staging.orders;
    """)

    cursor.execute("""
        SELECT COUNT(*)
        FROM warehouse.dim_product;
    """)

    count = cursor.fetchone()[0]

    require(
        count == EXPECTED_PRODUCTS,
        "Product dimension count mismatch"
    )

    print("Products loaded:", count)


# ======================================================
# 7. CREATE GEOGRAPHY DIMENSION
# ======================================================

def load_geography(cursor):

    print("\n[5] LOADING GEOGRAPHY DIMENSION")

    cursor.execute("""
        INSERT INTO warehouse.dim_geography (
            country_region,
            region,
            state_province,
            city,
            postal_code
        )
        SELECT DISTINCT
            country_region,
            region,
            state_province,
            city,
            COALESCE(postal_code, '')
        FROM staging.orders;
    """)

    cursor.execute("""
        SELECT COUNT(*)
        FROM warehouse.dim_geography;
    """)

    print(
        "Geographical records loaded:",
        cursor.fetchone()[0]
    )


# ======================================================
# 8. CREATE DATE DIMENSION
# ======================================================

def load_dates(cursor):

    print("\n[6] LOADING DATE DIMENSION")

    cursor.execute("""
        WITH date_bounds AS (

            SELECT
                MIN(order_date) AS start_date,
                MAX(
                    GREATEST(order_date, ship_date)
                ) AS end_date
            FROM staging.orders

        ),

        calendar AS (

            SELECT generate_series(
                start_date::timestamp,
                end_date::timestamp,
                INTERVAL '1 day'
            )::date AS full_date

            FROM date_bounds
        )

        INSERT INTO warehouse.dim_date (
            date_key,
            full_date,
            year,
            quarter,
            month,
            month_name,
            day_of_month,
            day_of_week,
            day_name,
            is_weekend
        )

        SELECT
            TO_CHAR(full_date, 'YYYYMMDD')::integer,
            full_date,
            EXTRACT(YEAR FROM full_date)::integer,
            EXTRACT(QUARTER FROM full_date)::integer,
            EXTRACT(MONTH FROM full_date)::integer,
            TO_CHAR(full_date, 'FMMonth'),
            EXTRACT(DAY FROM full_date)::integer,
            EXTRACT(ISODOW FROM full_date)::integer,
            TO_CHAR(full_date, 'FMDay'),
            EXTRACT(ISODOW FROM full_date) IN (6, 7)

        FROM calendar;
    """)

    cursor.execute("""
        SELECT
            COUNT(*),
            MIN(full_date),
            MAX(full_date)
        FROM warehouse.dim_date;
    """)

    count, first_date, last_date = (
        cursor.fetchone()
    )

    print("Calendar dates loaded:", count)
    print("First calendar date:", first_date)
    print("Last calendar date:", last_date)


# ======================================================
# 9. CREATE SALES FACT TABLE
# ======================================================

def load_fact_sales(cursor):

    print("\n[7] LOADING SALES FACT TABLE")

    cursor.execute("""
        INSERT INTO warehouse.fact_sales (
            row_id,
            order_id,
            customer_id,
            product_key,
            geography_id,
            order_date_key,
            ship_date_key,
            ship_mode,
            sales,
            quantity,
            discount,
            profit,
            shipping_days,
            is_returned
        )

        SELECT
            s.row_id,
            s.order_id,
            c.customer_id,
            p.product_key,
            g.geography_id,
            od.date_key,
            sd.date_key,
            s.ship_mode,
            s.sales,
            s.quantity,
            s.discount,
            s.profit,
            s.shipping_days,
            s.is_returned

        FROM staging.orders s

        INNER JOIN warehouse.dim_customer c
            ON s.customer_id = c.customer_id

        INNER JOIN warehouse.dim_product p
            ON s.product_key = p.product_key

        INNER JOIN warehouse.dim_geography g
            ON s.country_region = g.country_region
            AND s.region = g.region
            AND s.state_province = g.state_province
            AND s.city = g.city
            AND COALESCE(s.postal_code, '') =
                g.postal_code

        INNER JOIN warehouse.dim_date od
            ON s.order_date = od.full_date

        INNER JOIN warehouse.dim_date sd
            ON s.ship_date = sd.full_date;
    """)

    cursor.execute("""
        SELECT COUNT(*)
        FROM warehouse.fact_sales;
    """)

    print(
        "Sales transactions loaded:",
        cursor.fetchone()[0]
    )


# ======================================================
# 10. VALIDATE THE COMPLETE WAREHOUSE
# ======================================================

def validate_warehouse(cursor):

    print("\n[8] VALIDATING DATA WAREHOUSE")

    cursor.execute("""
        SELECT
            COUNT(*),
            COUNT(DISTINCT order_id),
            COUNT(DISTINCT customer_id),
            COUNT(DISTINCT product_key),
            SUM(sales),
            SUM(profit),
            SUM(quantity),
            COUNT(DISTINCT order_id)
                FILTER (WHERE is_returned)
        FROM warehouse.fact_sales;
    """)

    (
        rows,
        orders,
        customers,
        products,
        revenue,
        profit,
        quantity,
        returns
    ) = cursor.fetchone()

    require(
        rows == EXPECTED_ROWS,
        "Fact table record count mismatch"
    )

    require(
        orders == EXPECTED_ORDERS,
        "Order count mismatch"
    )

    require(
        customers == EXPECTED_CUSTOMERS,
        "Customer count mismatch"
    )

    require(
        products == EXPECTED_PRODUCTS,
        "Product count mismatch"
    )

    require(
        returns == EXPECTED_RETURNS,
        "Returned order count mismatch"
    )

    require(
        quantity == EXPECTED_QUANTITY,
        "Quantity reconciliation failed"
    )

    check_money(
        revenue,
        EXPECTED_REVENUE,
        "Warehouse revenue"
    )

    check_money(
        profit,
        EXPECTED_PROFIT,
        "Warehouse profit"
    )

    # Ensure every staging record has a matching
    # warehouse record with unchanged financial data.

    cursor.execute("""
        SELECT COUNT(*)
        FROM staging.orders s

        LEFT JOIN warehouse.fact_sales f
            ON s.row_id = f.row_id

        WHERE f.row_id IS NULL
            OR s.sales IS DISTINCT FROM f.sales
            OR s.profit IS DISTINCT FROM f.profit
            OR s.quantity IS DISTINCT FROM f.quantity
            OR s.discount IS DISTINCT FROM f.discount
            OR s.is_returned IS DISTINCT FROM f.is_returned;
    """)

    mismatches = cursor.fetchone()[0]

    require(
        mismatches == 0,
        f"Source-to-fact mismatches: {mismatches}"
    )

    # Validate shipping duration against actual dates.

    cursor.execute("""
        SELECT COUNT(*)

        FROM warehouse.fact_sales f

        JOIN warehouse.dim_date od
            ON f.order_date_key = od.date_key

        JOIN warehouse.dim_date sd
            ON f.ship_date_key = sd.date_key

        WHERE f.shipping_days !=
            (sd.full_date - od.full_date);
    """)

    shipping_mismatches = cursor.fetchone()[0]

    require(
        shipping_mismatches == 0,
        "Shipping duration reconciliation failed"
    )

    table_counts = {}

    tables = [
        "staging.orders",
        "warehouse.dim_customer",
        "warehouse.dim_product",
        "warehouse.dim_geography",
        "warehouse.dim_date",
        "warehouse.fact_sales"
    ]

    for table in tables:

        cursor.execute(
            f"SELECT COUNT(*) FROM {table};"
        )

        table_counts[table] = (
            cursor.fetchone()[0]
        )

    print("\nTABLE RECORD COUNTS")

    for table, count in table_counts.items():

        print(f"{table:<30} {count:,}")

    print("\nFINANCIAL RECONCILIATION")

    print("Revenue:", f"${revenue:,.2f}")
    print("Profit:", f"${profit:,.2f}")
    print("Quantity:", f"{quantity:,}")
    print("Orders:", f"{orders:,}")
    print("Returned orders:", returns)

    print("\nRecord count validation: PASSED")
    print("Financial reconciliation: PASSED")
    print("Source-to-fact validation: PASSED")
    print("Shipping reconciliation: PASSED")

    return {

        "status": "success",

        "total_transaction_rows": rows,

        "total_orders": orders,

        "total_customers": customers,

        "total_products": products,

        "total_revenue": float(
            round(revenue, 2)
        ),

        "total_profit": float(
            round(profit, 2)
        ),

        "total_quantity": quantity,

        "returned_orders": returns,

        "profit_margin_pct": float(
            round(profit / revenue * 100, 2)
        ),

        "source_to_fact_mismatches": mismatches,

        "shipping_mismatches": shipping_mismatches,

        "table_counts": table_counts,

        "validation": {
            "record_counts": True,
            "financial_reconciliation": True,
            "source_to_fact": True,
            "shipping_duration": True
        }
    }


# ======================================================
# 11. MAIN ELT PIPELINE
# ======================================================

def main():

    start_time = time.perf_counter()

    print("=" * 65)
    print("RETAILLENS - AUTOMATED WAREHOUSE LOADER")
    print("=" * 65)

    rows = extract_data()

    connection = None
    cursor = None

    try:

        connection = get_connection()

        connection.autocommit = False

        cursor = connection.cursor()

        load_staging(cursor, rows)

        load_customers(cursor)

        load_products(cursor)

        load_geography(cursor)

        load_dates(cursor)

        load_fact_sales(cursor)

        summary = validate_warehouse(cursor)

        connection.commit()

        print("\nDatabase transaction: COMMITTED")

    except Exception as error:

        if connection is not None:
            connection.rollback()

        print("\nWAREHOUSE LOADING FAILED")
        print("Database changes rolled back.")
        print("Error:", error)

        raise

    finally:

        if cursor is not None:
            cursor.close()

        if connection is not None:
            connection.close()

    summary["execution_seconds"] = round(
        time.perf_counter() - start_time,
        2
    )

    output_file = (
        REPORT_DIR / "warehouse_load_summary.json"
    )

    with output_file.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            summary,
            file,
            indent=4,
            allow_nan=False
        )

    print("\nReport saved to:", output_file)

    print(
        "Execution time:",
        summary["execution_seconds"],
        "seconds"
    )

    print("\n" + "=" * 65)
    print("WAREHOUSE LOADING COMPLETED SUCCESSFULLY")
    print("=" * 65)


if __name__ == "__main__":

    main()
