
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
print("RETAILLENS - CUSTOMER INTELLIGENCE")
print("=" * 65)

# ======================================================
# 2. LOAD DATA
# ======================================================

df = pd.read_csv(
    DATA_FILE,
    dtype={
        "postal_code": "string",
        "customer_id": "string",
        "order_id": "string"
    },
    parse_dates=["order_date", "ship_date"]
)

print("\nTransaction lines:", len(df))
print("Unique customers:", df["customer_id"].nunique())

# ======================================================
# 3. DEFINE THE RFM REFERENCE DATE
# ======================================================

# Use the day after the final date in the dataset.
# This ensures reproducible historical analysis.

snapshot_date = (
    df["order_date"].max() +
    pd.Timedelta(days=1)
)

print("\nRFM reference date:", snapshot_date.date())

# ======================================================
# 4. CUSTOMER-LEVEL AGGREGATION
# ======================================================

customers = (
    df.groupby("customer_id")
    .agg(
        first_purchase=("order_date", "min"),
        last_purchase=("order_date", "max"),
        frequency=("order_id", "nunique"),
        monetary=("sales", "sum"),
        total_profit=("profit", "sum"),
        total_units=("quantity", "sum"),
        average_discount=("discount", "mean"),
        transaction_lines=("row_id", "count")
    )
    .reset_index()
)

# Recency in days

customers["recency"] = (
    snapshot_date -
    customers["last_purchase"]
).dt.days

# Additional customer metrics

customers["profit_margin_pct"] = (
    customers["total_profit"] /
    customers["monetary"] * 100
)

customers["average_order_value"] = (
    customers["monetary"] /
    customers["frequency"]
)

customers["customer_lifespan_days"] = (
    customers["last_purchase"] -
    customers["first_purchase"]
).dt.days

customers["is_repeat_customer"] = (
    customers["frequency"] > 1
)

# ======================================================
# 5. CALCULATE CUSTOMER RETURN BEHAVIOUR
# ======================================================

returned_orders = (
    df.loc[df["is_returned"] == True]
    .groupby("customer_id")["order_id"]
    .nunique()
)

customers["returned_orders"] = (
    customers["customer_id"]
    .map(returned_orders)
    .fillna(0)
    .astype(int)
)

customers["return_rate_pct"] = (
    customers["returned_orders"] /
    customers["frequency"] * 100
)

# ======================================================
# 6. RFM SCORING
# ======================================================

# Percentile-based scoring keeps customers
# with equal values at the same score.

def calculate_score(series, higher_is_better=True):

    percentile = series.rank(
        method="average",
        pct=True,
        ascending=higher_is_better
    )

    return (
        np.ceil(percentile * 5)
        .clip(1, 5)
        .astype(int)
    )


customers["r_score"] = calculate_score(
    customers["recency"],
    higher_is_better=False
)

customers["f_score"] = calculate_score(
    customers["frequency"],
    higher_is_better=True
)

customers["m_score"] = calculate_score(
    customers["monetary"],
    higher_is_better=True
)

customers["rfm_score"] = (
    customers["r_score"].astype(str) +
    customers["f_score"].astype(str) +
    customers["m_score"].astype(str)
)

customers["rfm_total_score"] = (
    customers["r_score"] +
    customers["f_score"] +
    customers["m_score"]
)

# ======================================================
# 7. ASSIGN CUSTOMER SEGMENTS
# ======================================================

def assign_segment(row):

    r = row["r_score"]
    f = row["f_score"]
    m = row["m_score"]

    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"

    if r <= 2 and f >= 4 and m >= 4:
        return "Cannot Lose Them"

    if r <= 2 and (f >= 3 or m >= 4):
        return "At Risk"

    if r >= 3 and f >= 4:
        return "Loyal Customers"

    if r >= 4 and 2 <= f <= 3:
        return "Potential Loyalists"

    if r >= 4 and f == 1:
        return "New Customers"

    if r <= 2 and f <= 2:
        return "Hibernating"

    return "Needs Attention"


customers["rfm_segment"] = customers.apply(
    assign_segment,
    axis=1
)

print("\nRFM SEGMENT DISTRIBUTION")

print(
    customers["rfm_segment"].value_counts()
)

# ======================================================
# 8. SEGMENT PERFORMANCE
# ======================================================

segments = (
    customers.groupby("rfm_segment")
    .agg(
        customers=("customer_id", "count"),
        revenue=("monetary", "sum"),
        profit=("total_profit", "sum"),
        orders=("frequency", "sum"),
        average_recency=("recency", "mean"),
        average_frequency=("frequency", "mean"),
        average_spending=("monetary", "mean"),
        returned_orders=("returned_orders", "sum")
    )
    .reset_index()
)

segments["customer_share_pct"] = (
    segments["customers"] /
    len(customers) * 100
)

segments["revenue_share_pct"] = (
    segments["revenue"] /
    customers["monetary"].sum() * 100
)

segments["profit_margin_pct"] = (
    segments["profit"] /
    segments["revenue"] * 100
)

segments["return_rate_pct"] = (
    segments["returned_orders"] /
    segments["orders"] * 100
)

segments = segments.sort_values(
    "revenue",
    ascending=False
)

print("\nCUSTOMER SEGMENT PERFORMANCE")

print(
    segments[
        [
            "rfm_segment",
            "customers",
            "revenue",
            "profit",
            "profit_margin_pct"
        ]
    ].round(2).to_string(index=False)
)

# ======================================================
# 9. HIGH-VALUE CUSTOMER ANALYSIS
# ======================================================

top_customers = customers.nlargest(
    10, "monetary"
)

top_profitable_customers = customers.nlargest(
    10, "total_profit"
)

loss_customers = customers[
    customers["total_profit"] < 0
].sort_values("total_profit")

at_risk_customers = customers[
    customers["rfm_segment"].isin(
        ["At Risk", "Cannot Lose Them"]
    )
].sort_values(
    "monetary",
    ascending=False
)

# ======================================================
# 10. CUSTOMER REVENUE CONCENTRATION
# ======================================================

customer_pareto = customers.sort_values(
    "monetary",
    ascending=False
).reset_index(drop=True)

customer_pareto["customer_rank"] = (
    np.arange(1, len(customer_pareto) + 1)
)

customer_pareto["cumulative_customer_pct"] = (
    customer_pareto["customer_rank"] /
    len(customer_pareto) * 100
)

customer_pareto["cumulative_revenue_pct"] = (
    customer_pareto["monetary"].cumsum() /
    customer_pareto["monetary"].sum() * 100
)

top_20_count = int(
    np.ceil(len(customers) * 0.20)
)

top_20_revenue_share = (
    customer_pareto.head(top_20_count)["monetary"].sum()
    / customers["monetary"].sum() * 100
)

# ======================================================
# 11. VALIDATE RESULTS
# ======================================================

assert customers["customer_id"].is_unique

assert len(customers) == df["customer_id"].nunique()

assert customers["recency"].gt(0).all()

assert customers["frequency"].gt(0).all()

assert customers["return_rate_pct"].between(
    0, 100
).all()

assert customers[
    ["r_score", "f_score", "m_score"]
].isin([1, 2, 3, 4, 5]).all().all()

assert customers["rfm_segment"].notna().all()

assert segments["customers"].sum() == len(customers)

assert np.isclose(
    customers["monetary"].sum(),
    df["sales"].sum(),
    rtol=0,
    atol=0.01
)

assert np.isclose(
    customers["total_profit"].sum(),
    df["profit"].sum(),
    rtol=0,
    atol=0.01
)

assert np.isclose(
    segments["revenue"].sum(),
    df["sales"].sum(),
    rtol=0,
    atol=0.01
)

assert np.isclose(
    segments["profit"].sum(),
    df["profit"].sum(),
    rtol=0,
    atol=0.01
)

print("\nCustomer validation: PASSED")
print("Financial reconciliation: PASSED")

# ======================================================
# 12. EXPORT ANALYTICAL REPORTS
# ======================================================

customers.to_csv(
    REPORT_DIR / "customer_rfm_analysis.csv",
    index=False
)

segments.to_csv(
    REPORT_DIR / "customer_segment_performance.csv",
    index=False
)

top_customers.to_csv(
    REPORT_DIR / "top_10_customers.csv",
    index=False
)

top_profitable_customers.to_csv(
    REPORT_DIR / "top_10_profitable_customers.csv",
    index=False
)

loss_customers.to_csv(
    REPORT_DIR / "loss_making_customers.csv",
    index=False
)

at_risk_customers.to_csv(
    REPORT_DIR / "at_risk_customers.csv",
    index=False
)

customer_pareto.to_csv(
    REPORT_DIR / "customer_pareto_analysis.csv",
    index=False
)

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


# ======================================================
# 14. CHART 1 - CUSTOMER SEGMENT DISTRIBUTION
# ======================================================

plot_data = segments.sort_values("customers")

fig, ax = plt.subplots(figsize=(12, 7))

bars = ax.barh(
    plot_data["rfm_segment"],
    plot_data["customers"],
    color=BLUE
)

ax.bar_label(bars, padding=4)

ax.set_title(
    "RetailLens | Customer Segment Distribution",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Number of Customers")
ax.margins(x=0.15)

save_chart(
    fig,
    "23_customer_segments.png"
)

# ======================================================
# 15. CHART 2 - REVENUE BY CUSTOMER SEGMENT
# ======================================================

plot_data = segments.sort_values("revenue")

fig, ax = plt.subplots(figsize=(12, 7))

bars = ax.barh(
    plot_data["rfm_segment"],
    plot_data["revenue"],
    color=BLUE
)

ax.bar_label(
    bars,
    labels=[
        f"${value:,.0f}"
        for value in plot_data["revenue"]
    ],
    padding=4
)

ax.set_title(
    "RetailLens | Revenue by Customer Segment",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Revenue ($)")

ax.xaxis.set_major_formatter(
    StrMethodFormatter("${x:,.0f}")
)

ax.margins(x=0.25)

save_chart(
    fig,
    "24_segment_revenue.png"
)

# ======================================================
# 16. CHART 3 - PROFIT BY CUSTOMER SEGMENT
# ======================================================

plot_data = segments.sort_values("profit")

fig, ax = plt.subplots(figsize=(12, 7))

ax.barh(
    plot_data["rfm_segment"],
    plot_data["profit"],
    color=np.where(
        plot_data["profit"] < 0,
        RED,
        GREEN
    )
)

ax.axvline(0, color=GREY, linewidth=1)

ax.set_title(
    "RetailLens | Profit by Customer Segment",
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
    "25_segment_profitability.png"
)

# ======================================================
# 17. CHART 4 - CUSTOMER RFM HEATMAP
# ======================================================

rfm_matrix = pd.crosstab(
    customers["r_score"],
    customers["f_score"]
).reindex(
    index=[5, 4, 3, 2, 1],
    columns=[1, 2, 3, 4, 5],
    fill_value=0
)

fig, ax = plt.subplots(figsize=(9, 7))

sns.heatmap(
    rfm_matrix,
    annot=True,
    fmt="d",
    cmap="Blues",
    linewidths=1,
    cbar_kws={"label": "Customer Count"},
    ax=ax
)

ax.set_title(
    "RetailLens | Recency and Frequency Matrix",
    fontsize=16,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Frequency Score")
ax.set_ylabel("Recency Score")

save_chart(
    fig,
    "26_rfm_heatmap.png"
)

# ======================================================
# 18. CHART 5 - CUSTOMER SEGMENT SCATTER PLOT
# ======================================================

fig, ax = plt.subplots(figsize=(13, 8))

sns.scatterplot(
    data=customers,
    x="recency",
    y="monetary",
    hue="rfm_segment",
    size="frequency",
    sizes=(20, 180),
    alpha=0.70,
    palette="tab10",
    ax=ax
)

ax.set_title(
    "RetailLens | Customer Value and Recency",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Days Since Last Purchase")
ax.set_ylabel("Total Customer Spending ($)")

ax.yaxis.set_major_formatter(
    StrMethodFormatter("${x:,.0f}")
)

ax.legend(
    bbox_to_anchor=(1.02, 1),
    loc="upper left",
    fontsize=9
)

save_chart(
    fig,
    "27_customer_rfm_scatter.png"
)

# ======================================================
# 19. CHART 6 - CUSTOMER REVENUE CONCENTRATION
# ======================================================

fig, ax = plt.subplots(figsize=(11, 6))

ax.plot(
    np.r_[0, customer_pareto["cumulative_customer_pct"]],
    np.r_[0, customer_pareto["cumulative_revenue_pct"]],
    linewidth=3,
    color=BLUE
)

ax.axhline(
    80,
    linestyle="--",
    color=RED,
    label="80% Revenue"
)

ax.axvline(
    20,
    linestyle="--",
    color=GREEN,
    label="20% Customers"
)

ax.set_title(
    "RetailLens | Customer Revenue Concentration",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Cumulative Customers (%)")
ax.set_ylabel("Cumulative Revenue (%)")

ax.set_xlim(0, 100)
ax.set_ylim(0, 105)

ax.legend()

save_chart(
    fig,
    "28_customer_pareto.png"
)

# ======================================================
# 20. CHART 7 - CUSTOMER PROFITABILITY
# ======================================================

fig, ax = plt.subplots(figsize=(11, 7))

ax.scatter(
    customers["monetary"],
    customers["total_profit"],
    c=np.where(
        customers["total_profit"] < 0,
        RED,
        GREEN
    ),
    alpha=0.65,
    s=30
)

ax.axhline(0, color=GREY, linewidth=1)

ax.set_title(
    "RetailLens | Customer Revenue vs Profit",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Customer Revenue ($)")
ax.set_ylabel("Customer Profit ($)")

save_chart(
    fig,
    "29_customer_profitability.png"
)

# ======================================================
# 21. GENERATE BUSINESS SUMMARY
# ======================================================

champions = customers[
    customers["rfm_segment"] == "Champions"
]

best_segment = segments.loc[
    segments["revenue"].idxmax()
]

most_profitable_segment = segments.loc[
    segments["profit"].idxmax()
]

summary = {
    "reference_date": str(snapshot_date.date()),

    "total_customers": int(len(customers)),

    "customer_segments": int(
        customers["rfm_segment"].nunique()
    ),

    "repeat_customers": int(
        customers["is_repeat_customer"].sum()
    ),

    "average_recency_days": round(
        float(customers["recency"].mean()), 2
    ),

    "average_customer_orders": round(
        float(customers["frequency"].mean()), 2
    ),

    "average_customer_spending": round(
        float(customers["monetary"].mean()), 2
    ),

    "champion_customers": int(len(champions)),

    "champion_customer_revenue": round(
        float(champions["monetary"].sum()), 2
    ),

    "champion_customer_profit": round(
        float(champions["total_profit"].sum()), 2
    ),

    "at_risk_and_cannot_lose_customers": int(
        len(at_risk_customers)
    ),

    "historical_revenue_from_at_risk_customers": round(
        float(at_risk_customers["monetary"].sum()), 2
    ),

    "loss_making_customers": int(
        len(loss_customers)
    ),

    "total_losses_from_loss_making_customers": round(
        float(abs(loss_customers["total_profit"].sum())), 2
    ),

    "highest_revenue_customer_segment": str(
        best_segment["rfm_segment"]
    ),

    "highest_segment_revenue": round(
        float(best_segment["revenue"]), 2
    ),

    "most_profitable_customer_segment": str(
        most_profitable_segment["rfm_segment"]
    ),

    "highest_segment_profit": round(
        float(most_profitable_segment["profit"]), 2
    ),

    "top_20_pct_customer_revenue_share": round(
        float(top_20_revenue_share), 2
    ),

    "segment_distribution": {
        str(name): int(count)
        for name, count in
        customers["rfm_segment"].value_counts().items()
    }
}

with open(
    REPORT_DIR / "customer_analysis_summary.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(summary, file, indent=4)

print("\n" + "=" * 65)
print("CUSTOMER INTELLIGENCE FINDINGS")
print("=" * 65)

for name, value in summary.items():

    print(
        name.replace("_", " ").title(),
        ":",
        value
    )

print("\nReports saved to:", REPORT_DIR)
print("Charts saved to:", IMAGE_DIR)

print("\nCUSTOMER ANALYSIS COMPLETED SUCCESSFULLY")
