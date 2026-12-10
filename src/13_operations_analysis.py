
from pathlib import Path
import json

import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter

# ======================================================
# 1. PROJECT CONFIGURATION
# ======================================================

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    BASE_DIR / "data/processed/orders_enriched.csv"
)

REPORT_DIR = BASE_DIR / "reports/analytics"
IMAGE_DIR = BASE_DIR / "images/eda"

REPORT_DIR.mkdir(parents=True, exist_ok=True)
IMAGE_DIR.mkdir(parents=True, exist_ok=True)

plt.style.use("seaborn-v0_8-whitegrid")

BLUE = "#2563EB"
GREEN = "#059669"
RED = "#DC2626"
GREY = "#64748B"

print("=" * 65)
print("RETAILLENS - OPERATIONAL PERFORMANCE")
print("=" * 65)

# ======================================================
# 2. LOAD DATA
# ======================================================

df = pd.read_csv(
    DATA_FILE,
    dtype={"postal_code": "string"},
    parse_dates=["order_date", "ship_date"]
)

print("\nTransaction lines:", len(df))
print("Unique orders:", df["order_id"].nunique())

# ======================================================
# 3. CREATE ORDER-LEVEL DATASET
# ======================================================

def single_or_multiple(values):

    unique_values = values.dropna().unique()

    if len(unique_values) == 1:
        return unique_values[0]

    return "Multiple"


orders = (
    df.groupby("order_id")
    .agg(
        order_date=("order_date", "min"),
        ship_date=("ship_date", "max"),
        shipping_days=("shipping_days", "max"),
        ship_mode=("ship_mode", single_or_multiple),
        region=("region", single_or_multiple),
        customer_id=("customer_id", single_or_multiple),
        revenue=("sales", "sum"),
        profit=("profit", "sum"),
        units=("quantity", "sum"),
        transaction_lines=("row_id", "count"),
        is_returned=("is_returned", "max")
    )
    .reset_index()
)

orders["is_slow_shipping"] = (
    orders["shipping_days"] > 5
)

orders["shipping_band"] = pd.cut(
    orders["shipping_days"],
    bins=[-1, 0, 2, 5, np.inf],
    labels=[
        "Same Day",
        "1-2 Days",
        "3-5 Days",
        "6+ Days"
    ]
)

orders["order_year_month"] = (
    orders["order_date"].dt.strftime("%Y-%m")
)

orders["profit_margin_pct"] = (
    orders["profit"] /
    orders["revenue"] * 100
)

orders.to_csv(
    REPORT_DIR / "order_operations.csv",
    index=False
)

print("\nOrder-level dataset created.")
print("Total orders:", len(orders))

# ======================================================
# 4. OPERATIONAL AGGREGATION FUNCTION
# ======================================================

def operational_performance(group_columns):

    result = (
        orders.groupby(
            group_columns,
            observed=True
        )
        .agg(
            total_orders=("order_id", "count"),
            revenue=("revenue", "sum"),
            profit=("profit", "sum"),
            average_shipping_days=("shipping_days", "mean"),
            median_shipping_days=("shipping_days", "median"),
            maximum_shipping_days=("shipping_days", "max"),
            returned_orders=("is_returned", "sum"),
            slow_shipping_orders=("is_slow_shipping", "sum")
        )
        .reset_index()
    )

    result["return_rate_pct"] = (
        result["returned_orders"] /
        result["total_orders"] * 100
    )

    result["slow_shipping_rate_pct"] = (
        result["slow_shipping_orders"] /
        result["total_orders"] * 100
    )

    result["profit_margin_pct"] = (
        result["profit"] /
        result["revenue"] * 100
    )

    return result


# ======================================================
# 5. SHIPPING METHOD PERFORMANCE
# ======================================================

shipping_modes = operational_performance(
    ["ship_mode"]
).sort_values("average_shipping_days")

shipping_modes.to_csv(
    REPORT_DIR / "shipping_mode_performance.csv",
    index=False
)

print("\n1. SHIPPING METHOD PERFORMANCE")
print(shipping_modes.round(2).to_string(index=False))

# ======================================================
# 6. SHIPPING DURATION PERFORMANCE
# ======================================================

shipping_bands = operational_performance(
    ["shipping_band"]
).sort_values("shipping_band")

shipping_bands.to_csv(
    REPORT_DIR / "shipping_band_performance.csv",
    index=False
)

print("\n2. SHIPPING DURATION PERFORMANCE")
print(shipping_bands.round(2).to_string(index=False))

# ======================================================
# 7. RETURNED VS NON-RETURNED ORDERS
# ======================================================

return_comparison = operational_performance(
    ["is_returned"]
)

return_comparison["return_status"] = (
    return_comparison["is_returned"].map({
        False: "Not Marked Returned",
        True: "Returned"
    })
)

return_comparison.to_csv(
    REPORT_DIR / "returned_vs_regular_orders.csv",
    index=False
)

returned = orders.loc[
    orders["is_returned"]
].copy()

not_returned = orders.loc[
    ~orders["is_returned"]
].copy()

print("\n3. RETURNED ORDER COMPARISON")
print(
    return_comparison.round(2)
    .to_string(index=False)
)

# ======================================================
# 8. SUBCATEGORY RETURN ANALYSIS
# ======================================================

# One observation per order and subcategory.
# A returned order can contain multiple subcategories.

order_subcategories = df[
    ["order_id", "sub_category", "is_returned"]
].drop_duplicates(
    subset=["order_id", "sub_category"]
)

subcategory_returns = (
    order_subcategories.groupby("sub_category")
    .agg(
        total_orders=("order_id", "nunique"),
        returned_orders=("is_returned", "sum")
    )
    .reset_index()
)

subcategory_returns["return_rate_pct"] = (
    subcategory_returns["returned_orders"] /
    subcategory_returns["total_orders"] * 100
)

subcategory_returns = (
    subcategory_returns.sort_values(
        "return_rate_pct",
        ascending=False
    )
)

subcategory_returns.to_csv(
    REPORT_DIR / "subcategory_return_analysis.csv",
    index=False
)

print("\n4. SUBCATEGORY RETURN ANALYSIS")
print(
    subcategory_returns.round(2)
    .to_string(index=False)
)

# ======================================================
# 9. REGIONAL OPERATIONS
# ======================================================

regional_operations = operational_performance(
    ["region"]
)

regional_operations.to_csv(
    REPORT_DIR / "regional_operations.csv",
    index=False
)

# ======================================================
# 10. MONTHLY OPERATIONAL TRENDS
# ======================================================

monthly_operations = operational_performance(
    ["order_year_month"]
).sort_values("order_year_month")

monthly_operations["period"] = pd.to_datetime(
    monthly_operations["order_year_month"],
    format="%Y-%m"
)

monthly_operations.to_csv(
    REPORT_DIR / "monthly_operations.csv",
    index=False
)

# ======================================================
# 11. SLOW SHIPPING INVESTIGATION
# ======================================================

slow_orders = orders.loc[
    orders["is_slow_shipping"]
].copy()

regular_shipping = orders.loc[
    ~orders["is_slow_shipping"]
].copy()

slow_orders.to_csv(
    REPORT_DIR / "slow_shipping_orders.csv",
    index=False
)

slow_return_rate = (
    slow_orders["is_returned"].mean() * 100
)

regular_return_rate = (
    regular_shipping["is_returned"].mean() * 100
)

# ======================================================
# 12. VALIDATE RESULTS
# ======================================================

assert orders["order_id"].is_unique

assert len(orders) == df["order_id"].nunique()

assert orders["shipping_days"].ge(0).all()

assert orders["shipping_band"].notna().all()

assert orders["is_returned"].sum() == (
    df.loc[df["is_returned"], "order_id"].nunique()
)

assert np.isclose(
    orders["revenue"].sum(),
    df["sales"].sum(),
    rtol=0,
    atol=0.01
)

assert np.isclose(
    orders["profit"].sum(),
    df["profit"].sum(),
    rtol=0,
    atol=0.01
)

for table in [
    shipping_modes,
    shipping_bands,
    return_comparison,
    regional_operations,
    monthly_operations
]:

    assert table["total_orders"].sum() == len(orders)

    assert table["returned_orders"].sum() == len(returned)

    assert table["return_rate_pct"].between(0, 100).all()

    assert np.isclose(
        table["revenue"].sum(),
        df["sales"].sum(),
        rtol=0,
        atol=0.01
    )

    assert np.isclose(
        table["profit"].sum(),
        df["profit"].sum(),
        rtol=0,
        atol=0.01
    )

print("\nOperational validation: PASSED")
print("Financial reconciliation: PASSED")

# ======================================================
# 13. CHART HELPER
# ======================================================

def save_chart(fig, filename):

    fig.tight_layout()

    fig.savefig(
        IMAGE_DIR / filename,
        dpi=200,
        bbox_inches="tight",
        facecolor="white"
    )

    plt.close(fig)

    print("Chart saved:", filename)


def bar_chart(
    data,
    label,
    metric,
    title,
    ylabel,
    filename,
    fmt="%.2f",
    color=BLUE
):

    fig, ax = plt.subplots(figsize=(11, 6))

    bars = ax.bar(
        data[label].astype(str),
        data[metric],
        color=color
    )

    ax.bar_label(
        bars,
        fmt=fmt,
        padding=5
    )

    ax.set_title(
        title,
        fontsize=16,
        fontweight="bold",
        pad=20
    )

    ax.set_ylabel(ylabel)
    ax.margins(y=0.20)

    save_chart(fig, filename)


# ======================================================
# 14. CHART 1 - SHIPPING DURATION DISTRIBUTION
# ======================================================

fig, ax = plt.subplots(figsize=(11, 6))

days = orders["shipping_days"].value_counts().sort_index()

ax.bar(
    days.index,
    days.values,
    color=BLUE
)

ax.set_title(
    "RetailLens | Order Shipping Duration",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Days Until Shipment")
ax.set_ylabel("Number of Orders")
ax.set_xticks(days.index)

save_chart(
    fig,
    "39_shipping_duration_distribution.png"
)

# ======================================================
# 15. CHART 2 - SHIPPING METHOD SPEED
# ======================================================

bar_chart(
    shipping_modes,
    "ship_mode",
    "average_shipping_days",
    "RetailLens | Shipping Speed by Method",
    "Average Days Until Shipment",
    "40_shipping_method_speed.png"
)

# ======================================================
# 16. CHART 3 - RETURNS BY SHIPPING METHOD
# ======================================================

bar_chart(
    shipping_modes,
    "ship_mode",
    "return_rate_pct",
    "RetailLens | Return Rate by Shipping Method",
    "Returned Orders (%)",
    "41_shipping_method_return_rate.png",
    fmt="%.2f%%"
)

# ======================================================
# 17. CHART 4 - RETURNS BY SHIPPING DURATION
# ======================================================

bar_chart(
    shipping_bands,
    "shipping_band",
    "return_rate_pct",
    "RetailLens | Return Rate by Shipping Duration",
    "Returned Orders (%)",
    "42_shipping_duration_return_rate.png",
    fmt="%.2f%%"
)

# ======================================================
# 18. CHART 5 - RETURNS BY SUBCATEGORY
# ======================================================

plot_data = subcategory_returns.sort_values(
    "return_rate_pct"
)

fig, ax = plt.subplots(figsize=(12, 9))

bars = ax.barh(
    plot_data["sub_category"],
    plot_data["return_rate_pct"],
    color=BLUE
)

ax.bar_label(
    bars,
    fmt="%.2f%%",
    padding=4
)

ax.set_title(
    "RetailLens | Returned Order Rate by Subcategory",
    fontsize=16,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Returned Orders Containing Subcategory (%)")
ax.margins(x=0.20)

save_chart(
    fig,
    "43_subcategory_return_rate.png"
)

# ======================================================
# 19. CHART 6 - MONTHLY RETURN TRENDS
# ======================================================

fig, ax = plt.subplots(figsize=(14, 6))

ax.plot(
    monthly_operations["period"],
    monthly_operations["return_rate_pct"],
    color=BLUE,
    marker="o",
    markersize=4,
    linewidth=2
)

ax.axhline(
    len(returned) / len(orders) * 100,
    color=RED,
    linestyle="--",
    label="Overall Return Rate"
)

ax.set_title(
    "RetailLens | Monthly Order Return Rate",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Order Month")
ax.set_ylabel("Returned Orders (%)")

ax.legend()
fig.autofmt_xdate()

save_chart(
    fig,
    "44_monthly_return_trend.png"
)

# ======================================================
# 20. CHART 7 - MONTHLY SHIPPING PERFORMANCE
# ======================================================

fig, ax = plt.subplots(figsize=(14, 6))

ax.plot(
    monthly_operations["period"],
    monthly_operations["average_shipping_days"],
    color=GREEN,
    marker="o",
    markersize=4,
    linewidth=2
)

ax.set_title(
    "RetailLens | Monthly Shipping Performance",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Order Month")
ax.set_ylabel("Average Days Until Shipment")

fig.autofmt_xdate()

save_chart(
    fig,
    "45_monthly_shipping_trend.png"
)

# ======================================================
# 21. CHART 8 - SLOW VS REGULAR SHIPPING RETURNS
# ======================================================

shipping_comparison = pd.DataFrame({
    "shipping_status": [
        "Within 5 Days",
        "Above 5 Days"
    ],
    "return_rate_pct": [
        regular_return_rate,
        slow_return_rate
    ]
})

bar_chart(
    shipping_comparison,
    "shipping_status",
    "return_rate_pct",
    "RetailLens | Shipping Duration and Returns",
    "Returned Orders (%)",
    "46_slow_shipping_returns.png",
    fmt="%.2f%%"
)

# ======================================================
# 22. GENERATE BUSINESS SUMMARY
# ======================================================

fastest_mode = shipping_modes.loc[
    shipping_modes["average_shipping_days"].idxmin()
]

slowest_mode = shipping_modes.loc[
    shipping_modes["average_shipping_days"].idxmax()
]

highest_return_mode = shipping_modes.loc[
    shipping_modes["return_rate_pct"].idxmax()
]

highest_return_subcategory = subcategory_returns.iloc[0]


def rounded_or_none(value):

    if pd.isna(value):
        return None

    return round(float(value), 2)


summary = {

    "total_orders":
        int(len(orders)),

    "returned_orders":
        int(len(returned)),

    "return_rate_pct":
        round(len(returned) / len(orders) * 100, 2),

    "average_shipping_days":
        round(float(orders["shipping_days"].mean()), 2),

    "median_shipping_days":
        float(orders["shipping_days"].median()),

    "maximum_shipping_days":
        int(orders["shipping_days"].max()),

    "same_day_orders":
        int((orders["shipping_days"] == 0).sum()),

    "slow_shipping_orders":
        int(len(slow_orders)),

    "slow_shipping_rate_pct":
        round(len(slow_orders) / len(orders) * 100, 2),

    "fastest_shipping_method":
        str(fastest_mode["ship_mode"]),

    "fastest_method_average_days":
        round(float(fastest_mode["average_shipping_days"]), 2),

    "slowest_shipping_method":
        str(slowest_mode["ship_mode"]),

    "slowest_method_average_days":
        round(float(slowest_mode["average_shipping_days"]), 2),

    "highest_return_rate_shipping_method":
        str(highest_return_mode["ship_mode"]),

    "highest_shipping_method_return_rate_pct":
        round(float(highest_return_mode["return_rate_pct"]), 2),

    "highest_return_rate_subcategory":
        str(highest_return_subcategory["sub_category"]),

    "highest_subcategory_return_rate_pct":
        round(float(
            highest_return_subcategory["return_rate_pct"]
        ), 2),

    "returned_order_revenue":
        round(float(returned["revenue"].sum()), 2),

    "returned_order_revenue_share_pct":
        round(float(
            returned["revenue"].sum() /
            orders["revenue"].sum() * 100
        ), 2),

    "recorded_profit_on_returned_orders":
        round(float(returned["profit"].sum()), 2),

    "returned_orders_average_shipping_days":
        rounded_or_none(returned["shipping_days"].mean()),

    "non_returned_orders_average_shipping_days":
        rounded_or_none(not_returned["shipping_days"].mean()),

    "slow_shipping_return_rate_pct":
        rounded_or_none(slow_return_rate),

    "regular_shipping_return_rate_pct":
        rounded_or_none(regular_return_rate),

    "shipping_return_rate_difference_pp":
        rounded_or_none(
            slow_return_rate - regular_return_rate
        )
}

with open(
    REPORT_DIR / "operations_analysis_summary.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        summary,
        file,
        indent=4,
        allow_nan=False
    )

print("\n" + "=" * 65)
print("KEY OPERATIONAL FINDINGS")
print("=" * 65)

for name, value in summary.items():

    print(
        name.replace("_", " ").title(),
        ":",
        value
    )

print("\nReports saved to:", REPORT_DIR)
print("Charts saved to:", IMAGE_DIR)

print("\nOPERATIONS ANALYSIS COMPLETED SUCCESSFULLY")
