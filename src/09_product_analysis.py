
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
print("RETAILLENS - PRODUCT PROFITABILITY ANALYSIS")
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
print("Analytical products:", df["product_key"].nunique())

# ======================================================
# 3. AGGREGATION HELPER
# ======================================================

def aggregate_performance(group_columns):

    result = (
        df.groupby(group_columns)
        .agg(
            revenue=("sales", "sum"),
            profit=("profit", "sum"),
            units_sold=("quantity", "sum"),
            orders=("order_id", "nunique"),
            customers=("customer_id", "nunique"),
            average_discount=("discount", "mean"),
            transaction_lines=("row_id", "count"),
            loss_making_lines=("is_loss_making", "sum")
        )
        .reset_index()
    )

        # Align financial precision with PostgreSQL
    result["profit"] = result["profit"].round(6)
    
    result["profit_margin_pct"] = (
        result["profit"] /
        result["revenue"] * 100
    )

    result["average_discount_pct"] = (
        result["average_discount"] * 100
    )

    result["revenue_share_pct"] = (
        result["revenue"] /
        df["sales"].sum() * 100
    )

    result["loss_making_line_rate_pct"] = (
        result["loss_making_lines"] /
        result["transaction_lines"] * 100
    )

    return result


# ======================================================
# 4. CATEGORY PERFORMANCE
# ======================================================

category = aggregate_performance(
    ["category"]
)

category = category.sort_values(
    "revenue",
    ascending=False
)

category.to_csv(
    REPORT_DIR / "category_performance.csv",
    index=False
)

print("\n1. CATEGORY PERFORMANCE")

print(
    category[
        [
            "category",
            "revenue",
            "profit",
            "profit_margin_pct"
        ]
    ].round(2).to_string(index=False)
)

# ======================================================
# 5. SUBCATEGORY PERFORMANCE
# ======================================================

subcategory = aggregate_performance(
    ["category", "sub_category"]
)

subcategory = subcategory.sort_values(
    "profit",
    ascending=False
)

subcategory.to_csv(
    REPORT_DIR / "subcategory_performance.csv",
    index=False
)

print("\n2. SUBCATEGORY PERFORMANCE")

print(
    subcategory[
        [
            "sub_category",
            "revenue",
            "profit",
            "profit_margin_pct"
        ]
    ].round(2).to_string(index=False)
)

# ======================================================
# 6. INDIVIDUAL PRODUCT PERFORMANCE
# ======================================================

# Group by our analytical product key so that products
# sharing an original product ID are not combined.

products = aggregate_performance(
    ["product_key", "product_id", "product_name"]
)

products = products.sort_values(
    "revenue",
    ascending=False
)

products["profit_status"] = np.select(
    [
        products["profit"] < 0,
        products["profit"] > 0
    ],
    [
        "Loss Making",
        "Profitable"
    ],
    default="Break Even"
)

products.to_csv(
    REPORT_DIR / "product_performance.csv",
    index=False
)

print("\n3. INDIVIDUAL PRODUCT PERFORMANCE")
print("Products analysed:", len(products))

# ======================================================
# 7. TOP AND BOTTOM PRODUCTS
# ======================================================

top_revenue = products.nlargest(
    10, "revenue"
)

top_profit = products.nlargest(
    10, "profit"
)

loss_products = products.loc[
    products["profit"] < 0
].copy()

worst_products = loss_products.nsmallest(
    10, "profit"
)

top_revenue.to_csv(
    REPORT_DIR / "top_10_revenue_products.csv",
    index=False
)

top_profit.to_csv(
    REPORT_DIR / "top_10_profitable_products.csv",
    index=False
)

worst_products.to_csv(
    REPORT_DIR / "top_10_loss_making_products.csv",
    index=False
)

loss_products.to_csv(
    REPORT_DIR / "all_loss_making_products.csv",
    index=False
)

print("\n4. TOP REVENUE PRODUCTS")

print(
    top_revenue[
        ["product_name", "revenue", "profit"]
    ].round(2).to_string(index=False)
)

print("\n5. MOST PROFITABLE PRODUCTS")

print(
    top_profit[
        ["product_name", "revenue", "profit"]
    ].round(2).to_string(index=False)
)

print("\n6. LARGEST PRODUCT LOSSES")

print(
    worst_products[
        ["product_name", "revenue", "profit"]
    ].round(2).to_string(index=False)
)

# ======================================================
# 8. HIGH-REVENUE LOSS-MAKING PRODUCTS
# ======================================================

# Define high revenue as the top 25% of products
# according to total product revenue.

high_revenue_threshold = (
    products["revenue"].quantile(0.75)
)

high_revenue_losses = products.loc[
    (products["revenue"] >= high_revenue_threshold)
    & (products["profit"] < 0)
].sort_values("profit")

high_revenue_losses.to_csv(
    REPORT_DIR / "high_revenue_loss_products.csv",
    index=False
)

print("\n7. HIGH-REVENUE LOSS-MAKING PRODUCTS")

print(
    "High revenue threshold:",
    round(high_revenue_threshold, 2)
)

print(
    "Products identified:",
    len(high_revenue_losses)
)

# ======================================================
# 9. REVENUE CONCENTRATION - PARETO ANALYSIS
# ======================================================

pareto = products.sort_values(
    "revenue",
    ascending=False
).reset_index(drop=True)

pareto["product_rank"] = (
    np.arange(1, len(pareto) + 1)
)

pareto["cumulative_revenue_pct"] = (
    pareto["revenue"].cumsum() /
    pareto["revenue"].sum() * 100
)

pareto["cumulative_product_pct"] = (
    pareto["product_rank"] /
    len(pareto) * 100
)

products_for_80_pct = int(
    np.searchsorted(
        pareto["cumulative_revenue_pct"].to_numpy(),
        80
    ) + 1
)

top_20_pct_count = int(
    np.ceil(len(pareto) * 0.20)
)

top_20_pct_revenue_share = (
    pareto.head(top_20_pct_count)["revenue"].sum() /
    pareto["revenue"].sum() * 100
)

pareto.to_csv(
    REPORT_DIR / "product_pareto_analysis.csv",
    index=False
)

# ======================================================
# 10. CHART HELPER FUNCTIONS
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


def shorten_name(name, length=45):

    name = str(name)

    if len(name) <= length:
        return name

    return name[:length - 3] + "..."


def product_bar_chart(
    data,
    metric,
    title,
    filename
):

    data = data.sort_values(metric).copy()

    labels = [
        shorten_name(name)
        for name in data["product_name"]
    ]

    colors = np.where(
        data[metric] < 0,
        RED,
        GREEN if metric == "profit" else BLUE
    )

    fig, ax = plt.subplots(figsize=(13, 7))

    positions = np.arange(len(data))

    ax.barh(
        positions,
        data[metric],
        color=colors
    )

    ax.set_yticks(positions)
    ax.set_yticklabels(labels)

    ax.set_title(
        title,
        fontsize=16,
        fontweight="bold",
        pad=20
    )

    ax.set_xlabel(
        metric.title() + " ($)"
    )

    ax.xaxis.set_major_formatter(
        StrMethodFormatter("${x:,.0f}")
    )

    ax.axvline(0, color=GREY, linewidth=1)

    save_chart(fig, filename)


# ======================================================
# 11. CHART 1 - CATEGORY REVENUE
# ======================================================

fig, ax = plt.subplots(figsize=(10, 6))

bars = ax.bar(
    category["category"],
    category["revenue"],
    color=BLUE,
    width=0.6
)

ax.bar_label(
    bars,
    labels=[
        f"${value:,.0f}"
        for value in category["revenue"]
    ],
    padding=5
)

ax.set_title(
    "RetailLens | Revenue by Product Category",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_ylabel("Revenue ($)")

ax.yaxis.set_major_formatter(
    StrMethodFormatter("${x:,.0f}")
)

ax.margins(y=0.15)

save_chart(fig, "08_category_revenue.png")

# ======================================================
# 12. CHART 2 - CATEGORY PROFIT
# ======================================================

fig, ax = plt.subplots(figsize=(10, 6))

bars = ax.bar(
    category["category"],
    category["profit"],
    color=np.where(
        category["profit"] < 0,
        RED,
        GREEN
    ),
    width=0.6
)

ax.bar_label(
    bars,
    labels=[
        f"${value:,.0f}"
        for value in category["profit"]
    ],
    padding=5
)

ax.set_title(
    "RetailLens | Profit by Product Category",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_ylabel("Profit ($)")

ax.yaxis.set_major_formatter(
    StrMethodFormatter("${x:,.0f}")
)

ax.axhline(0, color=GREY, linewidth=1)
ax.margins(y=0.20)

save_chart(fig, "09_category_profit.png")

# ======================================================
# 13. CHART 3 - SUBCATEGORY PROFITABILITY
# ======================================================

plot_data = subcategory.sort_values("profit")

fig, ax = plt.subplots(figsize=(12, 9))

ax.barh(
    plot_data["sub_category"],
    plot_data["profit"],
    color=np.where(
        plot_data["profit"] < 0,
        RED,
        GREEN
    )
)

ax.axvline(
    0,
    color=GREY,
    linewidth=1
)

ax.set_title(
    "RetailLens | Profit by Product Subcategory",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Profit ($)")

ax.xaxis.set_major_formatter(
    StrMethodFormatter("${x:,.0f}")
)

save_chart(
    fig,
    "10_subcategory_profitability.png"
)

# ======================================================
# 14. CHARTS 4-6 - PRODUCT RANKINGS
# ======================================================

product_bar_chart(
    top_revenue,
    "revenue",
    "RetailLens | Top 10 Products by Revenue",
    "11_top_revenue_products.png"
)

product_bar_chart(
    top_profit,
    "profit",
    "RetailLens | Top 10 Profitable Products",
    "12_top_profitable_products.png"
)

product_bar_chart(
    worst_products,
    "profit",
    "RetailLens | Largest Product Losses",
    "13_loss_making_products.png"
)

# ======================================================
# 15. CHART 7 - REVENUE VS PROFIT
# ======================================================

fig, ax = plt.subplots(figsize=(12, 7))

profitable = products[
    products["profit"] >= 0
]

unprofitable = products[
    products["profit"] < 0
]

ax.scatter(
    profitable["revenue"],
    profitable["profit"],
    color=GREEN,
    alpha=0.55,
    label="Non-loss-making products",
    s=25
)

ax.scatter(
    unprofitable["revenue"],
    unprofitable["profit"],
    color=RED,
    alpha=0.65,
    label="Loss-making products",
    s=25
)

ax.axhline(
    0,
    color=GREY,
    linewidth=1
)

ax.axvline(
    high_revenue_threshold,
    linestyle="--",
    color=GREY,
    label="High revenue threshold"
)

ax.set_title(
    "RetailLens | Product Revenue vs Profit",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Product Revenue ($)")
ax.set_ylabel("Product Profit ($)")

ax.legend()

save_chart(
    fig,
    "14_product_revenue_vs_profit.png"
)

# ======================================================
# 16. CHART 8 - PARETO ANALYSIS
# ======================================================

fig, ax = plt.subplots(figsize=(11, 6))

ax.plot(
    pareto["cumulative_product_pct"],
    pareto["cumulative_revenue_pct"],
    color=BLUE,
    linewidth=3
)

ax.axhline(
    80,
    color=RED,
    linestyle="--",
    label="80% of revenue"
)

ax.axvline(
    20,
    color=GREEN,
    linestyle="--",
    label="20% of products"
)

ax.set_title(
    "RetailLens | Product Revenue Concentration",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Cumulative Products (%)")
ax.set_ylabel("Cumulative Revenue (%)")

ax.set_xlim(0, 100)
ax.set_ylim(0, 105)

ax.legend()

save_chart(
    fig,
    "15_product_pareto_analysis.png"
)

# ======================================================
# 17. VALIDATE ANALYTICAL TOTALS
# ======================================================

for table in [category, subcategory, products]:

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

assert len(products) == df["product_key"].nunique()

print("\nFinancial reconciliation: PASSED")

# ======================================================
# 18. GENERATE BUSINESS SUMMARY
# ======================================================

best_category = category.loc[
    category["profit"].idxmax()
]

best_revenue_category = category.loc[
    category["revenue"].idxmax()
]

best_subcategory = subcategory.loc[
    subcategory["profit"].idxmax()
]

worst_subcategory = subcategory.loc[
    subcategory["profit"].idxmin()
]

best_product = products.loc[
    products["profit"].idxmax()
]

worst_product = products.loc[
    products["profit"].idxmin()
]

summary = {

    "total_products":
        int(len(products)),

    "profitable_products":
        int((products["profit"] > 0).sum()),

    "loss_making_products":
        int(len(loss_products)),

    "break_even_products":
        int((products["profit"] == 0).sum()),

    "loss_making_product_pct":
        round(
            len(loss_products) /
            len(products) * 100,
            2
        ),

    "total_net_losses_from_loss_making_products":
        round(
            float(abs(loss_products["profit"].sum())),
            2
        ),

    "highest_revenue_category":
        str(best_revenue_category["category"]),

    "highest_revenue_category_sales":
        round(
            float(best_revenue_category["revenue"]),
            2
        ),

    "most_profitable_category":
        str(best_category["category"]),

    "highest_category_profit":
        round(float(best_category["profit"]), 2),

    "most_profitable_subcategory":
        str(best_subcategory["sub_category"]),

    "highest_subcategory_profit":
        round(float(best_subcategory["profit"]), 2),

    "least_profitable_subcategory":
        str(worst_subcategory["sub_category"]),

    "lowest_subcategory_profit":
        round(float(worst_subcategory["profit"]), 2),

    "loss_making_subcategories":
        int((subcategory["profit"] < 0).sum()),

    "most_profitable_product":
        str(best_product["product_name"]),

    "highest_product_profit":
        round(float(best_product["profit"]), 2),

    "least_profitable_product":
        str(worst_product["product_name"]),

    "lowest_product_profit":
        round(float(worst_product["profit"]), 2),

    "high_revenue_threshold":
        round(float(high_revenue_threshold), 2),

    "high_revenue_loss_making_products":
        int(len(high_revenue_losses)),

    "products_generating_80_pct_revenue":
        products_for_80_pct,

    "product_pct_generating_80_pct_revenue":
        round(
            products_for_80_pct /
            len(products) * 100,
            2
        ),

    "revenue_share_from_top_20_pct_products":
        round(float(top_20_pct_revenue_share), 2)
}

with open(
    REPORT_DIR / "product_analysis_summary.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(summary, file, indent=4)

# ======================================================
# 19. DISPLAY FINAL RESULTS
# ======================================================

print("\n" + "=" * 65)
print("KEY PRODUCT ANALYSIS FINDINGS")
print("=" * 65)

for name, value in summary.items():

    print(
        name.replace("_", " ").title(),
        ":",
        value
    )

print("\nReports saved to:", REPORT_DIR)
print("Charts saved to:", IMAGE_DIR)

print("\nPRODUCT ANALYSIS COMPLETED SUCCESSFULLY")
