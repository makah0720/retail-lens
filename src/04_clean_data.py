
from pathlib import Path
import hashlib
import json
import re
import math

import pandas as pd

# ======================================================
# 1. PROJECT CONFIGURATION
# ======================================================

BASE_DIR = Path(__file__).resolve().parents[1]

RAW_FILE = (
    BASE_DIR / "data/raw/sample_-_superstore.xls"
)

PROCESSED_DIR = BASE_DIR / "data/processed"
REPORT_DIR = BASE_DIR / "reports"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("RETAILLENS - DATA CLEANING PIPELINE")
print("=" * 65)

# ======================================================
# 2. LOAD ORIGINAL DATA
# ======================================================

orders = pd.read_excel(
    RAW_FILE,
    sheet_name="Orders",
    engine="xlrd",
    dtype={"Postal Code": "string"}
)

returns = pd.read_excel(
    RAW_FILE,
    sheet_name="Returns",
    engine="xlrd"
)

original_rows = len(orders)
original_sales = float(orders["Sales"].sum())
original_profit = float(orders["Profit"].sum())
original_quantity = int(orders["Quantity"].sum())

print("\n[1] RAW DATA LOADED")
print("Orders rows:", original_rows)
print("Returns rows:", len(returns))

# ======================================================
# 3. STANDARDISE COLUMN NAMES
# ======================================================

def standardise_column(name):

    name = str(name).strip().lower()
    name = re.sub(r"[^a-z0-9]+", "_", name)

    return name.strip("_")


orders.columns = [
    standardise_column(col)
    for col in orders.columns
]

returns.columns = [
    standardise_column(col)
    for col in returns.columns
]

print("\n[2] COLUMN NAMES STANDARDISED")
print(orders.columns.tolist())

# ======================================================
# 4. CLEAN TEXT VALUES
# ======================================================

text_columns = orders.select_dtypes(
    include=["object", "string", "str"]
).columns

for column in text_columns:

    orders[column] = (
        orders[column]
        .astype("string")
        .str.strip()
        .replace("", pd.NA)
    )

returns["order_id"] = (
    returns["order_id"]
    .astype("string")
    .str.strip()
)

returns["returned"] = (
    returns["returned"]
    .astype("string")
    .str.strip()
    .str.lower()
)

print("\n[3] TEXT VALUES STANDARDISED")

# ======================================================
# 5. REMOVE EXACT DUPLICATES
# ======================================================

duplicates = int(orders.duplicated().sum())

orders = orders.drop_duplicates().copy()

print("\n[4] DUPLICATE CHECK")
print("Exact duplicates removed:", duplicates)

# ======================================================
# 6. CORRECT DATA TYPES
# ======================================================

date_columns = ["order_date", "ship_date"]

for column in date_columns:

    orders[column] = pd.to_datetime(
        orders[column],
        errors="coerce"
    )

numeric_columns = [
    "sales",
    "quantity",
    "discount",
    "profit"
]

for column in numeric_columns:

    orders[column] = pd.to_numeric(
        orders[column],
        errors="coerce"
    )

orders["postal_code"] = (
    orders["postal_code"]
    .astype("string")
)

print("\n[5] DATA TYPES STANDARDISED")

# ======================================================
# 7. VALIDATE BUSINESS RULES
# ======================================================

validation_checks = {

    "Missing values":
        int(orders.isna().sum().sum()),

    "Duplicate row IDs":
        int(orders["row_id"].duplicated().sum()),

    "Invalid order dates":
        int(orders["order_date"].isna().sum()),

    "Invalid ship dates":
        int(orders["ship_date"].isna().sum()),

    "Shipping before order date":
        int((
            orders["ship_date"] <
            orders["order_date"]
        ).sum()),

    "Invalid sales":
        int((orders["sales"] <= 0).sum()),

    "Invalid quantities":
        int((
            (orders["quantity"] <= 0) |
            (orders["quantity"] % 1 != 0)
        ).sum()),

    "Invalid discounts":
        int((
            (orders["discount"] < 0) |
            (orders["discount"] > 1)
        ).sum())
}

print("\n[6] BUSINESS RULE VALIDATION")

for check, count in validation_checks.items():
    print(f"{check}: {count}")

failed_checks = {
    name: count
    for name, count in validation_checks.items()
    if count > 0
}

if failed_checks:
    raise ValueError(
        f"Data validation failed: {failed_checks}"
    )

orders["quantity"] = orders["quantity"].astype(int)

# ======================================================
# 8. CREATE ANALYTICAL PRODUCT KEYS
# ======================================================

def create_product_key(product_id, product_name):

    combined = json.dumps(
        [str(product_id), str(product_name)],
        ensure_ascii=False
    )

    return hashlib.sha256(
        combined.encode("utf-8")
    ).hexdigest()


orders["product_key"] = [

    create_product_key(product_id, product_name)

    for product_id, product_name in zip(
        orders["product_id"],
        orders["product_name"]
    )
]

product_mapping = orders[
    [
        "product_key",
        "product_id",
        "product_name",
        "category",
        "sub_category"
    ]
].drop_duplicates()

print("\n[7] ANALYTICAL PRODUCT IDENTIFIERS")

print(
    "Original product IDs:",
    orders["product_id"].nunique()
)

print(
    "Analytical product keys:",
    orders["product_key"].nunique()
)

# ======================================================
# 9. INTEGRATE RETURNS DATA
# ======================================================

if returns["order_id"].isna().any():
    raise ValueError("Missing return order IDs.")

if returns["order_id"].duplicated().any():
    raise ValueError("Duplicate return order IDs.")

if not returns["returned"].isin(["yes", "no"]).all():
    raise ValueError("Unexpected return status values.")

if not returns["order_id"].isin(orders["order_id"]).all():
    raise ValueError("Unmatched returned orders.")

returned_ids = set(
    returns.loc[
        returns["returned"] == "yes",
        "order_id"
    ]
)

orders["is_returned"] = (
    orders["order_id"].isin(returned_ids)
)

print("\n[8] RETURNS DATA INTEGRATED")

print(
    "Unique returned orders:",
    orders.loc[
        orders["is_returned"],
        "order_id"
    ].nunique()
)

# ======================================================
# 10. FINANCIAL RECONCILIATION
# ======================================================

cleaned_rows = len(orders)

cleaned_sales = float(orders["sales"].sum())
cleaned_profit = float(orders["profit"].sum())
cleaned_quantity = int(orders["quantity"].sum())

reconciliation = {

    "rows_match":
        original_rows == cleaned_rows,

    "sales_match":
        math.isclose(
            original_sales,
            cleaned_sales,
            rel_tol=0,
            abs_tol=0.01
        ),

    "profit_match":
        math.isclose(
            original_profit,
            cleaned_profit,
            rel_tol=0,
            abs_tol=0.01
        ),

    "quantity_match":
        original_quantity == cleaned_quantity
}

print("\n[9] FINANCIAL RECONCILIATION")

for check, result in reconciliation.items():
    print(check, ":", result)

if not all(reconciliation.values()):
    raise ValueError(
        "Cleaning changed the original totals. "
        "Review the records before exporting."
    )

# ======================================================
# 11. EXPORT CLEANED DATA
# ======================================================

orders.to_csv(
    PROCESSED_DIR / "orders_cleaned.csv",
    index=False
)

product_mapping.to_csv(
    PROCESSED_DIR / "product_mapping.csv",
    index=False
)

returns.to_csv(
    PROCESSED_DIR / "returns_cleaned.csv",
    index=False
)

# ======================================================
# 12. SAVE CLEANING REPORT
# ======================================================

summary = {

    "original_rows": original_rows,
    "cleaned_rows": cleaned_rows,
    "duplicates_removed": duplicates,
    "original_sales": original_sales,
    "cleaned_sales": cleaned_sales,
    "original_profit": original_profit,
    "cleaned_profit": cleaned_profit,
    "total_quantity": cleaned_quantity,

    "unique_product_ids":
        int(orders["product_id"].nunique()),

    "unique_product_keys":
        int(orders["product_key"].nunique()),

    "unique_customers":
        int(orders["customer_id"].nunique()),

    "returned_orders":
        int(
            orders.loc[
                orders["is_returned"],
                "order_id"
            ].nunique()
        ),

    "validation_checks": validation_checks,
    "reconciliation": reconciliation
}

with open(
    REPORT_DIR / "cleaning_summary.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(summary, file, indent=4)

print("\n[10] CLEANED DATA EXPORTED")

print("Cleaned rows:", cleaned_rows)
print(f"Total sales: ${cleaned_sales:,.2f}")
print(f"Total profit: ${cleaned_profit:,.2f}")

print("\nOutput files:")
print("data/processed/orders_cleaned.csv")
print("data/processed/product_mapping.csv")
print("data/processed/returns_cleaned.csv")
print("reports/cleaning_summary.json")

print("\n" + "=" * 65)
print("DATA CLEANING COMPLETED SUCCESSFULLY")
print("=" * 65)
