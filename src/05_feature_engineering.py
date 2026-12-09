
from pathlib import Path
import json
import math

import pandas as pd
import numpy as np

# ======================================================
# 1. PROJECT CONFIGURATION
# ======================================================

BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR / "data/processed/orders_cleaned.csv"
)

OUTPUT_FILE = (
    BASE_DIR / "data/processed/orders_enriched.csv"
)

REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("RETAILLENS - FEATURE ENGINEERING")
print("=" * 65)

# ======================================================
# 2. LOAD CLEANED DATA
# ======================================================

df = pd.read_csv(
    INPUT_FILE,
    dtype={
        "postal_code": "string",
        "order_id": "string",
        "customer_id": "string",
        "product_id": "string",
        "product_key": "string"
    },
    parse_dates=["order_date", "ship_date"]
)

original_rows = len(df)
original_columns = len(df.columns)
original_sales = df["sales"].sum()
original_profit = df["profit"].sum()
original_quantity = df["quantity"].sum()

print("\n[1] CLEANED DATA LOADED")
print("Rows:", original_rows)
print("Columns:", original_columns)

# ======================================================
# 3. DATE FEATURES
# ======================================================

df["order_year"] = df["order_date"].dt.year

df["order_month"] = df["order_date"].dt.month

df["order_month_name"] = (
    df["order_date"].dt.month_name()
)

df["order_year_month"] = (
    df["order_date"].dt.strftime("%Y-%m")
)

df["order_quarter"] = (
    "Q" + df["order_date"].dt.quarter.astype(str)
)

df["order_day_of_week"] = (
    df["order_date"].dt.day_name()
)

df["order_day_number"] = (
    df["order_date"].dt.dayofweek + 1
)

print("\n[2] DATE FEATURES CREATED")

# ======================================================
# 4. SHIPPING FEATURES
# ======================================================

df["shipping_days"] = (
    df["ship_date"] - df["order_date"]
).dt.days

df["shipping_band"] = pd.cut(
    df["shipping_days"],
    bins=[-1, 0, 2, 5, np.inf],
    labels=[
        "Same Day",
        "1-2 Days",
        "3-5 Days",
        "6+ Days"
    ]
)

print("\n[3] SHIPPING FEATURES CREATED")

# ======================================================
# 5. FINANCIAL FEATURES
# ======================================================

df["profit_margin_pct"] = (
    df["profit"] / df["sales"] * 100
)

df["sales_per_unit"] = (
    df["sales"] / df["quantity"]
)

df["profit_per_unit"] = (
    df["profit"] / df["quantity"]
)

df["estimated_cost"] = (
    df["sales"] - df["profit"]
)

df["is_loss_making"] = (
    df["profit"] < 0
)

df["profit_status"] = np.select(
    [
        df["profit"] < 0,
        df["profit"] > 0
    ],
    [
        "Loss Making",
        "Profitable"
    ],
    default="Break Even"
)

print("\n[4] FINANCIAL FEATURES CREATED")

# ======================================================
# 6. DISCOUNT FEATURES
# ======================================================

df["is_discounted"] = (
    df["discount"] > 0
)

df["discount_band"] = pd.cut(
    df["discount"],
    bins=[-0.01, 0, 0.20, 0.40, 1.00],
    labels=[
        "No Discount",
        "Low Discount",
        "Medium Discount",
        "High Discount"
    ],
    include_lowest=True
)

print("\n[5] DISCOUNT FEATURES CREATED")

# ======================================================
# 7. DATA VALIDATION
# ======================================================

numeric_features = [
    "profit_margin_pct",
    "sales_per_unit",
    "profit_per_unit",
    "estimated_cost",
    "shipping_days"
]

validation = {

    "row_count_preserved":
        len(df) == original_rows,

    "sales_preserved":
        math.isclose(
            df["sales"].sum(),
            original_sales,
            rel_tol=0,
            abs_tol=0.01
        ),

    "profit_preserved":
        math.isclose(
            df["profit"].sum(),
            original_profit,
            rel_tol=0,
            abs_tol=0.01
        ),

    "quantity_preserved":
        df["quantity"].sum() == original_quantity,

    "unique_row_ids":
        df["row_id"].is_unique,

    "no_missing_values":
        not df.isna().any().any(),

    "valid_shipping_days":
        df["shipping_days"].ge(0).all(),

    "finite_numeric_features":
        np.isfinite(
            df[numeric_features].to_numpy(
                dtype=float
            )
        ).all()
}

validation = {
    key: bool(value)
    for key, value in validation.items()
}

print("\n[6] VALIDATION RESULTS")

for check, result in validation.items():
    print(check, ":", result)

if not all(validation.values()):
    raise ValueError(
        "Feature engineering validation failed."
    )

# ======================================================
# 8. EXPORT ENRICHED DATA
# ======================================================

df.to_csv(
    OUTPUT_FILE,
    index=False
)

new_features = [
    "order_year",
    "order_month",
    "order_month_name",
    "order_year_month",
    "order_quarter",
    "order_day_of_week",
    "order_day_number",
    "shipping_days",
    "shipping_band",
    "profit_margin_pct",
    "sales_per_unit",
    "profit_per_unit",
    "estimated_cost",
    "is_loss_making",
    "profit_status",
    "is_discounted",
    "discount_band"
]

# ======================================================
# 9. GENERATE SUMMARY REPORT
# ======================================================

summary = {
    "total_rows": int(len(df)),
    "original_columns": original_columns,
    "final_columns": int(len(df.columns)),
    "new_features_created": len(new_features),
    "new_features": new_features,
    "total_sales": float(df["sales"].sum()),
    "total_profit": float(df["profit"].sum()),
    "average_line_shipping_days": float(
        df["shipping_days"].mean()
    ),
    "overall_profit_margin_pct": float(
        df["profit"].sum() /
        df["sales"].sum() * 100
    ),
    "loss_making_transaction_lines": int(
        df["is_loss_making"].sum()
    ),
    "discounted_transaction_lines": int(
        df["is_discounted"].sum()
    ),
    "validation": validation
}

with open(
    REPORT_DIR / "feature_engineering_summary.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(summary, file, indent=4)

# ======================================================
# 10. DISPLAY RESULTS
# ======================================================

print("\n[7] FEATURE ENGINEERING SUMMARY")

print("Total rows:", len(df))
print("Original columns:", original_columns)
print("Final columns:", len(df.columns))
print("New features:", len(new_features))

print("\nShipping duration summary:")
print(df["shipping_days"].describe())

print("\nProfit status distribution:")
print(df["profit_status"].value_counts())

print("\nDiscount band distribution:")
print(df["discount_band"].value_counts())

print("\nAverage line shipping days:",
      round(df["shipping_days"].mean(), 2))

print("\nOutput file:", OUTPUT_FILE)

print("\n" + "=" * 65)
print("FEATURE ENGINEERING COMPLETED SUCCESSFULLY")
print("=" * 65)
