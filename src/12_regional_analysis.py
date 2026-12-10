
from pathlib import Path
import json

import pandas as pd
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns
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
print("RETAILLENS - REGIONAL PERFORMANCE ANALYSIS")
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
print("Countries:", df["country_region"].nunique())
print("Regions:", df["region"].nunique())
print("Cities:", df["city"].nunique())

# ======================================================
# 3. REGIONAL AGGREGATION FUNCTION
# ======================================================

def geographical_performance(group_columns):

    result = (
        df.groupby(group_columns)
        .agg(
            revenue=("sales", "sum"),
            profit=("profit", "sum"),
            orders=("order_id", "nunique"),
            customers=("customer_id", "nunique"),
            units_sold=("quantity", "sum"),
            average_discount=("discount", "mean"),
            transaction_lines=("row_id", "count"),
            loss_making_lines=("is_loss_making", "sum")
        )
        .reset_index()
    )

    result["profit_margin_pct"] = (
        result["profit"] /
        result["revenue"] * 100
    )

    result["average_order_value"] = (
        result["revenue"] /
        result["orders"]
    )

    result["average_discount_pct"] = (
        result["average_discount"] * 100
    )

    result["revenue_share_pct"] = (
        result["revenue"] /
        df["sales"].sum() * 100
    )

    result["loss_making_rate_pct"] = (
        result["loss_making_lines"] /
        result["transaction_lines"] * 100
    )

    # Count distinct returned orders per group

    returned = (
        df.loc[df["is_returned"] == True]
        .groupby(group_columns)["order_id"]
        .nunique()
        .reset_index(name="returned_orders")
    )

    result = result.merge(
        returned,
        on=group_columns,
        how="left",
        validate="one_to_one"
    )

    result["returned_orders"] = (
        result["returned_orders"]
        .fillna(0)
        .astype(int)
    )

    result["return_rate_pct"] = (
        result["returned_orders"] /
        result["orders"] * 100
    )

    # Use the longest shipping duration per order

    shipping = (
        df.groupby(
            group_columns + ["order_id"]
        )["shipping_days"]
        .max()
        .reset_index()
    )

    shipping_summary = (
        shipping.groupby(group_columns)
        .agg(
            average_shipping_days=(
                "shipping_days", "mean"
            )
        )
        .reset_index()
    )

    result = result.merge(
        shipping_summary,
        on=group_columns,
        how="left",
        validate="one_to_one"
    )

    return result.sort_values(
        "revenue",
        ascending=False
    )


# ======================================================
# 4. COUNTRY PERFORMANCE
# ======================================================

countries = geographical_performance(
    ["country_region"]
)

countries.to_csv(
    REPORT_DIR / "country_performance.csv",
    index=False
)

print("\n1. COUNTRY PERFORMANCE")

print(
    countries[
        [
            "country_region",
            "revenue",
            "profit",
            "profit_margin_pct"
        ]
    ].round(2).to_string(index=False)
)

# ======================================================
# 5. REGIONAL PERFORMANCE
# ======================================================

regions = geographical_performance(
    ["region"]
)

regions.to_csv(
    REPORT_DIR / "regional_performance.csv",
    index=False
)

print("\n2. REGIONAL PERFORMANCE")

print(
    regions[
        [
            "region",
            "revenue",
            "profit",
            "profit_margin_pct",
            "return_rate_pct",
            "average_shipping_days"
        ]
    ].round(2).to_string(index=False)
)

# ======================================================
# 6. STATE AND PROVINCE PERFORMANCE
# ======================================================

states = geographical_performance(
    ["country_region", "state_province"]
)

states["location"] = (
    states["state_province"] + ", " +
    states["country_region"]
)

states.to_csv(
    REPORT_DIR / "state_performance.csv",
    index=False
)

loss_states = states[
    states["profit"] < 0
].sort_values("profit")

loss_states.to_csv(
    REPORT_DIR / "loss_making_states.csv",
    index=False
)

print("\n3. STATE AND PROVINCE PERFORMANCE")
print("Locations analysed:", len(states))
print("Loss-making locations:", len(loss_states))

# ======================================================
# 7. CITY PERFORMANCE
# ======================================================

cities = geographical_performance(
    [
        "country_region",
        "state_province",
        "city"
    ]
)

cities["location"] = (
    cities["city"] + ", " +
    cities["state_province"] + ", " +
    cities["country_region"]
)

cities.to_csv(
    REPORT_DIR / "city_performance.csv",
    index=False
)

top_cities = cities.nlargest(
    15, "revenue"
)

profitable_cities = cities.nlargest(
    15, "profit"
)

loss_cities = cities[
    cities["profit"] < 0
].sort_values("profit")

top_cities.to_csv(
    REPORT_DIR / "top_15_revenue_cities.csv",
    index=False
)

profitable_cities.to_csv(
    REPORT_DIR / "top_15_profitable_cities.csv",
    index=False
)

loss_cities.to_csv(
    REPORT_DIR / "loss_making_cities.csv",
    index=False
)

print("\n4. CITY PERFORMANCE")
print("City locations analysed:", len(cities))
print("Loss-making city locations:", len(loss_cities))

# ======================================================
# 8. REGIONAL CATEGORY PERFORMANCE
# ======================================================

regional_categories = geographical_performance(
    ["region", "category"]
)

regional_categories.to_csv(
    REPORT_DIR / "regional_category_performance.csv",
    index=False
)

# ======================================================
# 9. REGIONAL ANNUAL GROWTH
# ======================================================

regional_yearly = (
    df.groupby(["region", "order_year"])
    .agg(
        revenue=("sales", "sum"),
        profit=("profit", "sum"),
        orders=("order_id", "nunique")
    )
    .reset_index()
    .sort_values(["region", "order_year"])
)

regional_yearly["revenue_growth_pct"] = (
    regional_yearly.groupby("region")["revenue"]
    .pct_change() * 100
)

regional_yearly["profit_margin_pct"] = (
    regional_yearly["profit"] /
    regional_yearly["revenue"] * 100
)

regional_yearly.to_csv(
    REPORT_DIR / "regional_annual_growth.csv",
    index=False
)

# ======================================================
# 10. VALIDATE FINANCIAL TOTALS
# ======================================================

for table in [
    countries,
    regions,
    states,
    cities,
    regional_categories,
    regional_yearly
]:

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

for table in [countries, regions, states, cities]:

    assert table["return_rate_pct"].between(
        0, 100
    ).all()

    assert table["average_shipping_days"].ge(
        0
    ).all()

print("\nFinancial reconciliation: PASSED")

# ======================================================
# 11. CHART HELPER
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


def geographical_bar_chart(
    data,
    label_column,
    metric,
    title,
    filename
):

    data = data.sort_values(metric)

    fig, ax = plt.subplots(figsize=(12, 8))

    colors = np.where(
        data[metric] < 0,
        RED,
        GREEN if metric == "profit" else BLUE
    )

    ax.barh(
        data[label_column],
        data[metric],
        color=colors
    )

    ax.axvline(0, color=GREY, linewidth=1)

    ax.set_title(
        title,
        fontsize=16,
        fontweight="bold",
        pad=20
    )

    ax.set_xlabel(metric.title() + " ($)")

    ax.xaxis.set_major_formatter(
        StrMethodFormatter("${x:,.0f}")
    )

    save_chart(fig, filename)


# ======================================================
# 12. CHART 1 - REGIONAL REVENUE
# ======================================================

geographical_bar_chart(
    regions,
    "region",
    "revenue",
    "RetailLens | Revenue by Region",
    "30_regional_revenue.png"
)

# ======================================================
# 13. CHART 2 - REGIONAL PROFIT
# ======================================================

geographical_bar_chart(
    regions,
    "region",
    "profit",
    "RetailLens | Profit by Region",
    "31_regional_profit.png"
)

# ======================================================
# 14. CHART 3 - STATE PROFITABILITY
# ======================================================

# Select the ten strongest and weakest locations

state_extremes = pd.concat([
    states.nlargest(10, "profit"),
    states.nsmallest(10, "profit")
]).drop_duplicates(
    subset=["country_region", "state_province"]
)

geographical_bar_chart(
    state_extremes,
    "location",
    "profit",
    "RetailLens | State and Province Profitability",
    "32_state_profitability.png"
)

# ======================================================
# 15. CHART 4 - TOP REVENUE CITIES
# ======================================================

geographical_bar_chart(
    top_cities,
    "location",
    "revenue",
    "RetailLens | Top 15 Cities by Revenue",
    "33_top_revenue_cities.png"
)

# ======================================================
# 16. CHART 5 - LOSS-MAKING CITIES
# ======================================================

geographical_bar_chart(
    loss_cities.head(15),
    "location",
    "profit",
    "RetailLens | Largest City-Level Losses",
    "34_loss_making_cities.png"
)

# ======================================================
# 17. CHART 6 - REGIONAL CATEGORY HEATMAP
# ======================================================

heatmap_data = regional_categories.pivot(
    index="region",
    columns="category",
    values="profit_margin_pct"
)

fig, ax = plt.subplots(figsize=(10, 6))

sns.heatmap(
    heatmap_data,
    annot=True,
    fmt=".1f",
    cmap="RdYlGn",
    center=0,
    linewidths=1,
    cbar_kws={"label": "Profit Margin (%)"},
    ax=ax
)

ax.set_title(
    "RetailLens | Regional Category Profit Margins",
    fontsize=16,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Product Category")
ax.set_ylabel("Region")

save_chart(
    fig,
    "35_regional_category_heatmap.png"
)

# ======================================================
# 18. CHART 7 - REGIONAL SALES TRENDS
# ======================================================

fig, ax = plt.subplots(figsize=(12, 7))

sns.lineplot(
    data=regional_yearly,
    x="order_year",
    y="revenue",
    hue="region",
    marker="o",
    linewidth=2.5,
    ax=ax
)

ax.set_xticks(
    sorted(df["order_year"].unique())
)

ax.set_title(
    "RetailLens | Annual Regional Revenue Trends",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Year")
ax.set_ylabel("Revenue ($)")

ax.yaxis.set_major_formatter(
    StrMethodFormatter("${x:,.0f}")
)

save_chart(
    fig,
    "36_regional_revenue_trends.png"
)

# ======================================================
# 19. CHART 8 - REGIONAL RETURN RATE
# ======================================================

plot_data = regions.sort_values(
    "return_rate_pct",
    ascending=False
)

fig, ax = plt.subplots(figsize=(10, 6))

bars = ax.bar(
    plot_data["region"],
    plot_data["return_rate_pct"],
    color=BLUE
)

ax.bar_label(
    bars,
    fmt="%.2f%%",
    padding=5
)

ax.set_title(
    "RetailLens | Order Return Rate by Region",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_ylabel("Returned Orders (%)")
ax.margins(y=0.20)

save_chart(
    fig,
    "37_regional_return_rate.png"
)

# ======================================================
# 20. CHART 9 - REGIONAL SHIPPING PERFORMANCE
# ======================================================

plot_data = regions.sort_values(
    "average_shipping_days"
)

fig, ax = plt.subplots(figsize=(10, 6))

bars = ax.bar(
    plot_data["region"],
    plot_data["average_shipping_days"],
    color=BLUE
)

ax.bar_label(
    bars,
    fmt="%.2f",
    padding=5
)

ax.set_title(
    "RetailLens | Average Shipping Time by Region",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_ylabel("Average Shipping Days")
ax.margins(y=0.20)

save_chart(
    fig,
    "38_regional_shipping.png"
)

# ======================================================
# 21. GENERATE BUSINESS SUMMARY
# ======================================================

best_revenue_region = regions.loc[
    regions["revenue"].idxmax()
]

best_profit_region = regions.loc[
    regions["profit"].idxmax()
]

worst_profit_region = regions.loc[
    regions["profit"].idxmin()
]

highest_return_region = regions.loc[
    regions["return_rate_pct"].idxmax()
]

slowest_region = regions.loc[
    regions["average_shipping_days"].idxmax()
]

best_state = states.loc[
    states["profit"].idxmax()
]

worst_state = states.loc[
    states["profit"].idxmin()
]

best_city = cities.loc[
    cities["profit"].idxmax()
]

worst_city = cities.loc[
    cities["profit"].idxmin()
]

summary = {

    "countries_analysed":
        int(len(countries)),

    "regions_analysed":
        int(len(regions)),

    "state_province_locations_analysed":
        int(len(states)),

    "city_locations_analysed":
        int(len(cities)),

    "highest_revenue_region":
        str(best_revenue_region["region"]),

    "highest_regional_revenue":
        round(float(best_revenue_region["revenue"]), 2),

    "most_profitable_region":
        str(best_profit_region["region"]),

    "highest_regional_profit":
        round(float(best_profit_region["profit"]), 2),

    "least_profitable_region":
        str(worst_profit_region["region"]),

    "lowest_regional_profit":
        round(float(worst_profit_region["profit"]), 2),

    "most_profitable_state":
        str(best_state["location"]),

    "highest_state_profit":
        round(float(best_state["profit"]), 2),

    "least_profitable_state":
        str(worst_state["location"]),

    "lowest_state_profit":
        round(float(worst_state["profit"]), 2),

    "loss_making_states":
        int(len(loss_states)),

    "net_losses_from_loss_making_states":
        round(float(abs(loss_states["profit"].sum())), 2),

    "most_profitable_city":
        str(best_city["location"]),

    "highest_city_profit":
        round(float(best_city["profit"]), 2),

    "least_profitable_city":
        str(worst_city["location"]),

    "lowest_city_profit":
        round(float(worst_city["profit"]), 2),

    "loss_making_cities":
        int(len(loss_cities)),

    "highest_return_rate_region":
        str(highest_return_region["region"]),

    "highest_regional_return_rate_pct":
        round(
            float(highest_return_region["return_rate_pct"]),
            2
        ),

    "slowest_shipping_region":
        str(slowest_region["region"]),

    "slowest_region_average_shipping_days":
        round(
            float(slowest_region["average_shipping_days"]),
            2
        )
}

with open(
    REPORT_DIR / "regional_analysis_summary.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(summary, file, indent=4)

print("\n" + "=" * 65)
print("KEY REGIONAL ANALYSIS FINDINGS")
print("=" * 65)

for name, value in summary.items():

    print(
        name.replace("_", " ").title(),
        ":",
        value
    )

print("\nReports saved to:", REPORT_DIR)
print("Charts saved to:", IMAGE_DIR)

print("\nREGIONAL ANALYSIS COMPLETED SUCCESSFULLY")
