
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

BANDS = [
    "No Discount",
    "Low Discount",
    "Medium Discount",
    "High Discount"
]

print("=" * 65)
print("RETAILLENS - DISCOUNT ANALYSIS")
print("=" * 65)

# ======================================================
# 2. LOAD DATA
# ======================================================

df = pd.read_csv(
    DATA_FILE,
    dtype={"postal_code": "string"}
)

df["discount_pct"] = df["discount"] * 100

df["discount_band"] = pd.Categorical(
    df["discount_band"],
    categories=BANDS,
    ordered=True
)

print("\nDataset loaded successfully.")
print("Transaction rows:", len(df))

# ======================================================
# 3. AGGREGATION HELPER
# ======================================================

def analyse_discounts(group_columns):

    result = (
        df.groupby(group_columns, observed=True)
        .agg(
            revenue=("sales", "sum"),
            profit=("profit", "sum"),
            units_sold=("quantity", "sum"),
            orders=("order_id", "nunique"),
            transaction_lines=("row_id", "count"),
            loss_making_lines=("is_loss_making", "sum"),
            average_discount=("discount", "mean")
        )
        .reset_index()
    )

    result["profit_margin_pct"] = (
        result["profit"] /
        result["revenue"] * 100
    )

    result["loss_making_rate_pct"] = (
        result["loss_making_lines"] /
        result["transaction_lines"] * 100
    )

    result["average_profit_per_line"] = (
        result["profit"] /
        result["transaction_lines"]
    )

    result["average_discount_pct"] = (
        result["average_discount"] * 100
    )

    return result


# ======================================================
# 4. ANALYSIS BY EXACT DISCOUNT LEVEL
# ======================================================

discount_levels = analyse_discounts(
    ["discount_pct"]
).sort_values("discount_pct")

discount_levels.to_csv(
    REPORT_DIR / "discount_level_performance.csv",
    index=False
)

print("\n1. PERFORMANCE BY DISCOUNT LEVEL")

print(
    discount_levels[
        [
            "discount_pct",
            "revenue",
            "profit",
            "profit_margin_pct",
            "loss_making_rate_pct"
        ]
    ].round(2).to_string(index=False)
)

# ======================================================
# 5. ANALYSIS BY DISCOUNT BAND
# ======================================================

discount_bands = analyse_discounts(
    ["discount_band"]
).sort_values("discount_band")

discount_bands.to_csv(
    REPORT_DIR / "discount_band_performance.csv",
    index=False
)

print("\n2. PERFORMANCE BY DISCOUNT BAND")

print(
    discount_bands[
        [
            "discount_band",
            "revenue",
            "profit",
            "profit_margin_pct",
            "loss_making_rate_pct"
        ]
    ].round(2).to_string(index=False)
)

# ======================================================
# 6. DISCOUNTED VS NON-DISCOUNTED SALES
# ======================================================

comparison = analyse_discounts(
    ["is_discounted"]
)

comparison["discount_status"] = (
    comparison["is_discounted"].map({
        False: "No Discount",
        True: "Discounted"
    })
)

comparison.to_csv(
    REPORT_DIR / "discounted_vs_regular.csv",
    index=False
)

print("\n3. DISCOUNTED VS NON-DISCOUNTED")

print(
    comparison[
        [
            "discount_status",
            "revenue",
            "profit",
            "profit_margin_pct"
        ]
    ].round(2).to_string(index=False)
)

# ======================================================
# 7. CATEGORY DISCOUNT ANALYSIS
# ======================================================

category_discounts = analyse_discounts(
    ["category", "discount_band"]
)

category_discounts.to_csv(
    REPORT_DIR / "category_discount_analysis.csv",
    index=False
)

# ======================================================
# 8. SUBCATEGORY DISCOUNT ANALYSIS
# ======================================================

subcategory_discounts = analyse_discounts(
    ["category", "sub_category", "discount_band"]
)

subcategory_discounts.to_csv(
    REPORT_DIR / "subcategory_discount_analysis.csv",
    index=False
)

# Investigate previously identified loss-making groups
priority_groups = subcategory_discounts[
    subcategory_discounts["sub_category"].isin(
        ["Tables", "Bookcases", "Supplies"]
    )
]

priority_groups.to_csv(
    REPORT_DIR / "priority_discount_investigation.csv",
    index=False
)

print("\n4. PRIORITY SUBCATEGORY INVESTIGATION")

print(
    priority_groups[
        [
            "sub_category",
            "discount_band",
            "revenue",
            "profit",
            "profit_margin_pct"
        ]
    ].round(2).to_string(index=False)
)

# ======================================================
# 9. CORRELATION ANALYSIS
# ======================================================

pearson_profit = df["discount"].corr(
    df["profit"],
    method="pearson"
)

pearson_margin = df["discount"].corr(
    df["profit_margin_pct"],
    method="pearson"
)

print("\n5. CORRELATION ANALYSIS")

print(
    "Discount vs Profit:",
    round(pearson_profit, 4)
)

print(
    "Discount vs Profit Margin:",
    round(pearson_margin, 4)
)

# ======================================================
# 10. CHART HELPER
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


# ======================================================
# 11. CHART 1 - PROFIT BY DISCOUNT LEVEL
# ======================================================

fig, ax = plt.subplots(figsize=(12, 6))

labels = [
    f"{value:g}%"
    for value in discount_levels["discount_pct"]
]

ax.bar(
    labels,
    discount_levels["profit"],
    color=np.where(
        discount_levels["profit"] < 0,
        RED,
        GREEN
    )
)

ax.axhline(0, color=GREY, linewidth=1)

ax.set_title(
    "RetailLens | Profit by Discount Level",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Discount")
ax.set_ylabel("Total Profit ($)")

ax.yaxis.set_major_formatter(
    StrMethodFormatter("${x:,.0f}")
)

save_chart(
    fig,
    "16_profit_by_discount_level.png"
)

# ======================================================
# 12. CHART 2 - PROFIT MARGIN BY DISCOUNT
# ======================================================

fig, ax = plt.subplots(figsize=(12, 6))

ax.plot(
    discount_levels["discount_pct"],
    discount_levels["profit_margin_pct"],
    marker="o",
    linewidth=2.5,
    color=BLUE
)

ax.axhline(
    0,
    linestyle="--",
    color=RED,
    label="Break-even margin"
)

ax.set_title(
    "RetailLens | Discount and Profit Margin",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Discount (%)")
ax.set_ylabel("Aggregated Profit Margin (%)")

ax.legend()

save_chart(
    fig,
    "17_discount_profit_margin.png"
)

# ======================================================
# 13. CHART 3 - PROFIT BY DISCOUNT BAND
# ======================================================

fig, ax = plt.subplots(figsize=(11, 6))

bars = ax.bar(
    discount_bands["discount_band"].astype(str),
    discount_bands["profit"],
    color=np.where(
        discount_bands["profit"] < 0,
        RED,
        GREEN
    )
)

ax.bar_label(
    bars,
    labels=[
        f"${value:,.0f}"
        for value in discount_bands["profit"]
    ],
    padding=5
)

ax.axhline(0, color=GREY, linewidth=1)

ax.set_title(
    "RetailLens | Profit by Discount Band",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_ylabel("Total Profit ($)")

ax.yaxis.set_major_formatter(
    StrMethodFormatter("${x:,.0f}")
)

ax.margins(y=0.2)

save_chart(
    fig,
    "18_discount_band_profit.png"
)

# ======================================================
# 14. CHART 4 - LOSS RATE BY DISCOUNT
# ======================================================

fig, ax = plt.subplots(figsize=(12, 6))

ax.bar(
    labels,
    discount_levels["loss_making_rate_pct"],
    color=RED,
    alpha=0.85
)

ax.set_title(
    "RetailLens | Loss-Making Rate by Discount",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Discount")
ax.set_ylabel("Loss-Making Transaction Lines (%)")

ax.set_ylim(0, 105)

save_chart(
    fig,
    "19_discount_loss_rate.png"
)

# ======================================================
# 15. CHART 5 - DISCOUNT VS PROFIT SCATTER
# ======================================================

fig, ax = plt.subplots(figsize=(12, 7))

ax.scatter(
    df["discount_pct"],
    df["profit"],
    c=np.where(df["profit"] < 0, RED, GREEN),
    alpha=0.20,
    s=15
)

ax.axhline(
    0,
    color=GREY,
    linewidth=1
)

ax.set_title(
    "RetailLens | Transaction Discount vs Profit",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Discount (%)")
ax.set_ylabel("Transaction Profit ($)")

save_chart(
    fig,
    "20_discount_vs_profit.png"
)

# ======================================================
# 16. CHART 6 - CATEGORY DISCOUNT HEATMAP
# ======================================================

import seaborn as sns

heatmap_data = category_discounts.pivot(
    index="category",
    columns="discount_band",
    values="profit_margin_pct"
).reindex(columns=BANDS)

fig, ax = plt.subplots(figsize=(12, 6))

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
    "RetailLens | Category Profit Margin by Discount",
    fontsize=16,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Discount Band")
ax.set_ylabel("Product Category")

save_chart(
    fig,
    "21_category_discount_heatmap.png"
)

# ======================================================
# 17. CHART 7 - SUBCATEGORY DISCOUNT HEATMAP
# ======================================================

heatmap_data = subcategory_discounts.pivot(
    index="sub_category",
    columns="discount_band",
    values="profit_margin_pct"
).reindex(columns=BANDS)

fig, ax = plt.subplots(figsize=(12, 10))

sns.heatmap(
    heatmap_data,
    annot=True,
    fmt=".1f",
    cmap="RdYlGn",
    center=0,
    linewidths=0.5,
    cbar_kws={"label": "Profit Margin (%)"},
    ax=ax
)

ax.set_title(
    "RetailLens | Subcategory Discount Profitability",
    fontsize=16,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Discount Band")
ax.set_ylabel("Product Subcategory")

save_chart(
    fig,
    "22_subcategory_discount_heatmap.png"
)

# ======================================================
# 18. FINANCIAL RECONCILIATION
# ======================================================

for table in [
    discount_levels,
    discount_bands,
    comparison,
    category_discounts,
    subcategory_discounts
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

    assert table["transaction_lines"].sum() == len(df)

print("\nFinancial reconciliation: PASSED")

# ======================================================
# 19. IDENTIFY BUSINESS FINDINGS
# ======================================================

best_level = discount_levels.loc[
    discount_levels["profit"].idxmax()
]

worst_level = discount_levels.loc[
    discount_levels["profit"].idxmin()
]

best_band = discount_bands.loc[
    discount_bands["profit"].idxmax()
]

worst_band = discount_bands.loc[
    discount_bands["profit"].idxmin()
]

negative_levels = discount_levels[
    discount_levels["profit"] < 0
]

discounted = df[df["discount"] > 0]
regular = df[df["discount"] == 0]

high_discount = df[
    df["discount"] > 0.40
]

summary = {

    "total_discount_levels":
        int(len(discount_levels)),

    "average_line_discount_pct":
        round(float(df["discount_pct"].mean()), 2),

    "discounted_transaction_lines":
        int(len(discounted)),

    "non_discounted_transaction_lines":
        int(len(regular)),

    "discounted_line_rate_pct":
        round(len(discounted) / len(df) * 100, 2),

    "discounted_sales":
        round(float(discounted["sales"].sum()), 2),

    "discounted_profit":
        round(float(discounted["profit"].sum()), 2),

    "discounted_profit_margin_pct":
        round(float(
            discounted["profit"].sum() /
            discounted["sales"].sum() * 100
        ), 2),

    "non_discounted_profit":
        round(float(regular["profit"].sum()), 2),

    "non_discounted_profit_margin_pct":
        round(float(
            regular["profit"].sum() /
            regular["sales"].sum() * 100
        ), 2),

    "most_profitable_discount_level_pct":
        float(best_level["discount_pct"]),

    "highest_discount_level_profit":
        round(float(best_level["profit"]), 2),

    "least_profitable_discount_level_pct":
        float(worst_level["discount_pct"]),

    "lowest_discount_level_profit":
        round(float(worst_level["profit"]), 2),

    "most_profitable_discount_band":
        str(best_band["discount_band"]),

    "least_profitable_discount_band":
        str(worst_band["discount_band"]),

    "discount_levels_with_net_losses": [
        float(value)
        for value in negative_levels["discount_pct"]
    ],

    "first_observed_loss_making_discount_pct":
        float(negative_levels["discount_pct"].min())
        if not negative_levels.empty
        else None,

    "high_discount_transaction_lines":
        int(len(high_discount)),

    "high_discount_total_profit":
        round(float(high_discount["profit"].sum()), 2),

    "correlation_discount_profit":
        round(float(pearson_profit), 4),

    "correlation_discount_profit_margin":
        round(float(pearson_margin), 4)
}

# ======================================================
# 20. SAVE SUMMARY
# ======================================================

with open(
    REPORT_DIR / "discount_analysis_summary.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(summary, file, indent=4)

print("\n" + "=" * 65)
print("KEY DISCOUNT ANALYSIS FINDINGS")
print("=" * 65)

for name, value in summary.items():

    print(
        name.replace("_", " ").title(),
        ":",
        value
    )

print("\nReports saved to:", REPORT_DIR)
print("Charts saved to:", IMAGE_DIR)

print("\nDISCOUNT ANALYSIS COMPLETED SUCCESSFULLY")
