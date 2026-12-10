
from pathlib import Path
import json

import pandas as pd

# ======================================================
# 1. PROJECT CONFIGURATION
# ======================================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    BASE_DIR / "data/processed/orders_enriched.csv"
)

OUTPUT_DIR = BASE_DIR / "reports/analytics"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("RETAILLENS - EXECUTIVE BUSINESS KPIs")
print("=" * 65)

# ======================================================
# 2. LOAD DATA
# ======================================================

df = pd.read_csv(
    DATA_FILE,
    dtype={"postal_code": "string"},
    parse_dates=["order_date", "ship_date"]
)

print("\nDataset loaded successfully.")
print("Transaction rows:", len(df))

# ======================================================
# 3. FINANCIAL KPIs
# ======================================================

total_sales = df["sales"].sum()

total_profit = df["profit"].sum()

total_units = df["quantity"].sum()

estimated_total_cost = (
    total_sales - total_profit
)

profit_margin = (
    total_profit / total_sales * 100
)

# ======================================================
# 4. ORDER AND CUSTOMER KPIs
# ======================================================

total_orders = df["order_id"].nunique()

total_customers = df["customer_id"].nunique()

total_products = df["product_key"].nunique()

average_order_value = (
    total_sales / total_orders
)

average_units_per_order = (
    total_units / total_orders
)

revenue_per_customer = (
    total_sales / total_customers
)

# ======================================================
# 5. CUSTOMER RETENTION
# ======================================================

customer_orders = (
    df.groupby("customer_id")["order_id"]
    .nunique()
)

repeat_customers = (
    customer_orders > 1
).sum()

one_time_customers = (
    customer_orders == 1
).sum()

repeat_purchase_rate = (
    repeat_customers / total_customers * 100
)

# ======================================================
# 6. RETURNS ANALYSIS
# ======================================================

returned_orders = df.loc[
    df["is_returned"] == True,
    "order_id"
].nunique()

return_rate = (
    returned_orders / total_orders * 100
)

returned_order_sales = df.loc[
    df["is_returned"] == True,
    "sales"
].sum()

# ======================================================
# 7. SHIPPING PERFORMANCE
# ======================================================

# Use one shipping-duration observation per order.
# Where an order has multiple shipping dates,
# use its longest recorded shipping duration.

order_shipping = (
    df.groupby("order_id")["shipping_days"]
    .max()
)

average_shipping_days = order_shipping.mean()

same_day_orders = (
    order_shipping == 0
).sum()

slow_shipping_orders = (
    order_shipping > 5
).sum()

slow_shipping_rate = (
    slow_shipping_orders / total_orders * 100
)

# ======================================================
# 8. PROFITABILITY ANALYSIS
# ======================================================

loss_making_lines = df.loc[
    df["profit"] < 0
]

profitable_lines = df.loc[
    df["profit"] > 0
]

loss_making_rate = (
    len(loss_making_lines) / len(df) * 100
)

total_transaction_losses = abs(
    loss_making_lines["profit"].sum()
)

total_positive_profit = (
    profitable_lines["profit"].sum()
)

# ======================================================
# 9. DISCOUNT KPIs
# ======================================================

discounted_lines = (
    df["discount"] > 0
).sum()

discounted_line_rate = (
    discounted_lines / len(df) * 100
)

average_line_discount = (
    df["discount"].mean() * 100
)

# ======================================================
# 10. CONSOLIDATE BUSINESS KPIs
# ======================================================

kpis = {

    "total_revenue":
        round(float(total_sales), 2),

    "total_profit":
        round(float(total_profit), 2),

    "estimated_total_cost":
        round(float(estimated_total_cost), 2),

    "profit_margin_pct":
        round(float(profit_margin), 2),

    "total_orders":
        int(total_orders),

    "total_customers":
        int(total_customers),

    "analytical_products":
        int(total_products),

    "total_units_sold":
        int(total_units),

    "average_order_value":
        round(float(average_order_value), 2),

    "average_units_per_order":
        round(float(average_units_per_order), 2),

    "revenue_per_customer":
        round(float(revenue_per_customer), 2),

    "repeat_customers":
        int(repeat_customers),

    "one_time_customers":
        int(one_time_customers),

    "repeat_purchase_rate_pct":
        round(float(repeat_purchase_rate), 2),

    "returned_orders":
        int(returned_orders),

    "return_rate_pct":
        round(float(return_rate), 2),

    "sales_associated_with_returned_orders":
        round(float(returned_order_sales), 2),

    "average_order_shipping_days":
        round(float(average_shipping_days), 2),

    "same_day_orders":
        int(same_day_orders),

    "slow_shipping_orders":
        int(slow_shipping_orders),

    "slow_shipping_rate_pct":
        round(float(slow_shipping_rate), 2),

    "loss_making_transaction_lines":
        int(len(loss_making_lines)),

    "loss_making_rate_pct":
        round(float(loss_making_rate), 2),

    "total_transaction_losses":
        round(float(total_transaction_losses), 2),

    "total_positive_profit":
        round(float(total_positive_profit), 2),

    "discounted_transaction_lines":
        int(discounted_lines),

    "discounted_line_rate_pct":
        round(float(discounted_line_rate), 2),

    "average_line_discount_pct":
        round(float(average_line_discount), 2)
}

# ======================================================
# 11. DISPLAY RESULTS
# ======================================================

print("\nEXECUTIVE KPI SUMMARY")
print("-" * 65)

for name, value in kpis.items():

    label = name.replace("_", " ").title()

    if isinstance(value, float):
        print(f"{label:48} {value:,.2f}")

    else:
        print(f"{label:48} {value:,}")

# ======================================================
# 12. SAVE JSON REPORT
# ======================================================

json_file = OUTPUT_DIR / "business_kpis.json"

with open(
    json_file,
    "w",
    encoding="utf-8"
) as file:

    json.dump(kpis, file, indent=4)

# ======================================================
# 13. SAVE CSV REPORT
# ======================================================

kpi_table = pd.DataFrame(
    list(kpis.items()),
    columns=["metric", "value"]
)

csv_file = OUTPUT_DIR / "business_kpis.csv"

kpi_table.to_csv(
    csv_file,
    index=False
)

print("\n" + "=" * 65)
print("REPORTS GENERATED SUCCESSFULLY")
print("=" * 65)

print(json_file)
print(csv_file)

print("\nBUSINESS KPI ANALYSIS COMPLETED")
