
from pathlib import Path
from importlib import import_module
from decimal import Decimal
import json

import pandas as pd

# =====================================================
# 1. PROJECT CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    BASE_DIR / "data/processed/orders_enriched.csv"
)

REPORT_DIR = BASE_DIR / "reports/database"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

get_connection = import_module(
    "15_database_connection"
).get_connection

print("=" * 65)
print("RETAILLENS - PRODUCT PROFITABILITY RECONCILIATION")
print("=" * 65)

# =====================================================
# 2. PYTHON PRODUCT PROFITABILITY
# =====================================================

df = pd.read_csv(
    DATA_FILE,
    dtype={"product_key": "string"}
)

python_products = (
    df.groupby("product_key", as_index=False)
    .agg(
        python_profit=("profit", "sum"),
        product_name=("product_name", "first")
    )
)

print("\nPYTHON ANALYSIS")
print("Total products:", len(python_products))

print(
    "Loss-making products:",
    (python_products["python_profit"] < 0).sum()
)

print(
    "Profitable products:",
    (python_products["python_profit"] > 0).sum()
)

print(
    "Break-even products:",
    (python_products["python_profit"] == 0).sum()
)

# =====================================================
# 3. POSTGRESQL PRODUCT PROFITABILITY
# =====================================================

connection = get_connection()

cursor = connection.cursor()

try:

    cursor.execute("""
        SELECT
            product_key,
            SUM(profit) AS sql_profit
        FROM warehouse.fact_sales
        GROUP BY product_key
        ORDER BY product_key;
    """)

    records = cursor.fetchall()

finally:

    cursor.close()
    connection.close()

sql_products = pd.DataFrame(
    records,
    columns=["product_key", "sql_profit"]
)

print("\nPOSTGRESQL ANALYSIS")

print("Total products:", len(sql_products))

print(
    "Loss-making products:",
    (sql_products["sql_profit"] < 0).sum()
)

print(
    "Profitable products:",
    (sql_products["sql_profit"] > 0).sum()
)

print(
    "Break-even products:",
    (sql_products["sql_profit"] == 0).sum()
)

# =====================================================
# 4. COMPARE PYTHON AND POSTGRESQL
# =====================================================

comparison = python_products.merge(
    sql_products,
    on="product_key",
    how="outer",
    validate="one_to_one",
    indicator=True
)

if not comparison["_merge"].eq("both").all():
    raise ValueError(
        "Product keys differ between Python and SQL."
    )

comparison = comparison.drop(columns="_merge")

comparison["difference"] = comparison.apply(
    lambda row: (
        Decimal(str(row["python_profit"]))
        - row["sql_profit"]
    ),
    axis=1
)


def classify_profit(value):

    if value < 0:
        return "Loss Making"

    if value > 0:
        return "Profitable"

    return "Break Even"


comparison["python_status"] = (
    comparison["python_profit"]
    .apply(classify_profit)
)

comparison["sql_status"] = (
    comparison["sql_profit"]
    .apply(classify_profit)
)

comparison["status_matches"] = (
    comparison["python_status"]
    == comparison["sql_status"]
)

# =====================================================
# 5. INVESTIGATE CLASSIFICATION DIFFERENCES
# =====================================================

mismatches = comparison.loc[
    ~comparison["status_matches"]
].copy()

print("\nCLASSIFICATION MISMATCHES")

print("Mismatched products:", len(mismatches))

if mismatches.empty:

    print("No classification differences detected.")

else:

    for _, row in mismatches.iterrows():

        print("\nProduct:", row["product_name"])
        print("Product key:", row["product_key"])

        print(
            "Python profit:",
            repr(row["python_profit"])
        )

        print("SQL profit:", row["sql_profit"])
        print("Difference:", row["difference"])
        print("Python status:", row["python_status"])
        print("SQL status:", row["sql_status"])

# =====================================================
# 6. CHECK FOR NUMERICAL PRECISION DIFFERENCES
# =====================================================

comparison["python_profit_rounded"] = (
    comparison["python_profit"].round(6)
)

comparison["python_rounded_status"] = (
    comparison["python_profit_rounded"]
    .apply(classify_profit)
)

comparison["rounded_status_matches"] = (
    comparison["python_rounded_status"]
    == comparison["sql_status"]
)

remaining_mismatches = comparison.loc[
    ~comparison["rounded_status_matches"]
]

print("\nPRECISION RECONCILIATION")

print(
    "Mismatches before rounding:",
    len(mismatches)
)

print(
    "Mismatches after rounding:",
    len(remaining_mismatches)
)

max_difference = comparison[
    "difference"
].abs().max()

print(
    "Maximum absolute profit difference:",
    max_difference
)

# =====================================================
# 7. SAVE RECONCILIATION REPORTS
# =====================================================

comparison.to_csv(
    REPORT_DIR / "product_profit_reconciliation.csv",
    index=False
)

mismatches.to_csv(
    REPORT_DIR / "product_profit_mismatches.csv",
    index=False
)

summary = {
    "total_products": len(comparison),

    "python_loss_making_products": int(
        (comparison["python_profit"] < 0).sum()
    ),

    "sql_loss_making_products": int(
        (comparison["sql_profit"] < 0).sum()
    ),

    "python_break_even_products": int(
        (comparison["python_profit"] == 0).sum()
    ),

    "sql_break_even_products": int(
        (comparison["sql_profit"] == 0).sum()
    ),

    "classification_mismatches": len(mismatches),

    "mismatches_after_rounding": len(
        remaining_mismatches
    ),

    "maximum_absolute_profit_difference": str(
        max_difference
    ),

    "classification_reconciled": (
        remaining_mismatches.empty
    ),

    "financial_values_within_tolerance": (
        max_difference <= Decimal("0.000001")
    )
}

with open(
    REPORT_DIR / "profitability_reconciliation.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(summary, file, indent=4)

print("\nReports generated successfully.")

if (
    remaining_mismatches.empty
    and max_difference <= Decimal("0.000001")
):

    print("\nPROFITABILITY RECONCILIATION PASSED")

else:

    print("\nFURTHER INVESTIGATION REQUIRED")

print("=" * 65)
