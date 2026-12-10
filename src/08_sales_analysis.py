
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
print("RETAILLENS - SALES AND REVENUE ANALYSIS")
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
# 3. ANNUAL SALES ANALYSIS
# ======================================================

annual = (
    df.groupby("order_year")
    .agg(
        revenue=("sales", "sum"),
        profit=("profit", "sum"),
        orders=("order_id", "nunique"),
        customers=("customer_id", "nunique"),
        units_sold=("quantity", "sum")
    )
    .reset_index()
    .sort_values("order_year")
)

annual["profit_margin_pct"] = (
    annual["profit"] /
    annual["revenue"] * 100
)

annual["revenue_growth_pct"] = (
    annual["revenue"].pct_change() * 100
)

annual["profit_growth_pct"] = (
    annual["profit"].pct_change() * 100
)

annual["average_order_value"] = (
    annual["revenue"] /
    annual["orders"]
)

annual.to_csv(
    REPORT_DIR / "annual_sales_analysis.csv",
    index=False
)

print("\n1. ANNUAL SALES PERFORMANCE")
print(annual.round(2).to_string(index=False))

# ======================================================
# 4. MONTHLY SALES ANALYSIS
# ======================================================

monthly = (
    df.groupby("order_year_month")
    .agg(
        revenue=("sales", "sum"),
        profit=("profit", "sum"),
        orders=("order_id", "nunique"),
        units_sold=("quantity", "sum")
    )
    .reset_index()
)

monthly["period"] = pd.to_datetime(
    monthly["order_year_month"],
    format="%Y-%m"
)

monthly = monthly.sort_values("period")

monthly["profit_margin_pct"] = (
    monthly["profit"] /
    monthly["revenue"] * 100
)

monthly["monthly_growth_pct"] = (
    monthly["revenue"].pct_change() * 100
)

monthly.to_csv(
    REPORT_DIR / "monthly_sales_analysis.csv",
    index=False
)

print("\n2. MONTHLY SALES ANALYSIS")
print("Observed months:", len(monthly))

# ======================================================
# 5. SEASONAL SALES ANALYSIS
# ======================================================

seasonal = (
    df.groupby("order_month")
    .agg(
        revenue=("sales", "sum"),
        profit=("profit", "sum"),
        orders=("order_id", "nunique")
    )
    .reset_index()
    .sort_values("order_month")
)

seasonal["month_name"] = pd.to_datetime(
    seasonal["order_month"],
    format="%m"
).dt.strftime("%b")

seasonal["profit_margin_pct"] = (
    seasonal["profit"] /
    seasonal["revenue"] * 100
)

seasonal.to_csv(
    REPORT_DIR / "seasonal_sales_analysis.csv",
    index=False
)

# ======================================================
# 6. QUARTERLY ANALYSIS
# ======================================================

quarterly = (
    df.groupby(
        ["order_year", "order_quarter"]
    )
    .agg(
        revenue=("sales", "sum"),
        profit=("profit", "sum"),
        orders=("order_id", "nunique")
    )
    .reset_index()
    .sort_values(
        ["order_year", "order_quarter"]
    )
)

quarterly["profit_margin_pct"] = (
    quarterly["profit"] /
    quarterly["revenue"] * 100
)

quarterly["period"] = (
    quarterly["order_year"].astype(str)
    + " "
    + quarterly["order_quarter"]
)

quarterly.to_csv(
    REPORT_DIR / "quarterly_sales_analysis.csv",
    index=False
)

# ======================================================
# 7. HELPER FUNCTION FOR SAVING CHARTS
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
# 8. CHART 1 - ANNUAL REVENUE
# ======================================================

fig, ax = plt.subplots(figsize=(10, 6))

bars = ax.bar(
    annual["order_year"].astype(str),
    annual["revenue"],
    color=BLUE,
    width=0.6
)

ax.bar_label(
    bars,
    labels=[
        f"${value:,.0f}"
        for value in annual["revenue"]
    ],
    padding=5
)

ax.set_title(
    "RetailLens | Annual Sales Revenue",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Year")
ax.set_ylabel("Sales Revenue ($)")

ax.yaxis.set_major_formatter(
    StrMethodFormatter("${x:,.0f}")
)

ax.margins(y=0.15)

save_chart(fig, "01_annual_revenue.png")

# ======================================================
# 9. CHART 2 - MONTHLY REVENUE TREND
# ======================================================

fig, ax = plt.subplots(figsize=(14, 6))

ax.plot(
    monthly["period"],
    monthly["revenue"],
    color=BLUE,
    linewidth=2.3,
    marker="o",
    markersize=3
)

ax.fill_between(
    monthly["period"],
    monthly["revenue"],
    alpha=0.10,
    color=BLUE
)

ax.set_title(
    "RetailLens | Monthly Sales Revenue Trend",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Month")
ax.set_ylabel("Sales Revenue ($)")

ax.yaxis.set_major_formatter(
    StrMethodFormatter("${x:,.0f}")
)

fig.autofmt_xdate()

save_chart(fig, "02_monthly_revenue.png")

# ======================================================
# 10. CHART 3 - MONTHLY PROFIT
# ======================================================

fig, ax = plt.subplots(figsize=(15, 6))

colors = np.where(
    monthly["profit"] < 0,
    RED,
    GREEN
)

ax.bar(
    monthly["order_year_month"],
    monthly["profit"],
    color=colors
)

ax.axhline(
    0,
    color=GREY,
    linewidth=1
)

ax.set_title(
    "RetailLens | Monthly Profit Performance",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Month")
ax.set_ylabel("Profit ($)")

ax.tick_params(
    axis="x",
    rotation=90,
    labelsize=8
)

ax.yaxis.set_major_formatter(
    StrMethodFormatter("${x:,.0f}")
)

save_chart(fig, "03_monthly_profit.png")

# ======================================================
# 11. CHART 4 - ANNUAL PROFIT MARGIN
# ======================================================

fig, ax = plt.subplots(figsize=(10, 6))

ax.plot(
    annual["order_year"].astype(str),
    annual["profit_margin_pct"],
    color=GREEN,
    linewidth=3,
    marker="o",
    markersize=9
)

for year, margin in zip(
    annual["order_year"],
    annual["profit_margin_pct"]
):

    ax.annotate(
        f"{margin:.2f}%",
        (str(year), margin),
        xytext=(0, 12),
        textcoords="offset points",
        ha="center"
    )

ax.set_title(
    "RetailLens | Annual Profit Margin",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Year")
ax.set_ylabel("Profit Margin (%)")

ax.margins(y=0.25)

save_chart(fig, "04_annual_profit_margin.png")

# ======================================================
# 12. CHART 5 - SEASONAL SALES PATTERNS
# ======================================================

fig, ax = plt.subplots(figsize=(12, 6))

best_month_index = seasonal["revenue"].idxmax()

colors = [
    GREEN if index == best_month_index else BLUE
    for index in seasonal.index
]

ax.bar(
    seasonal["month_name"],
    seasonal["revenue"],
    color=colors
)

ax.set_title(
    "RetailLens | Sales by Calendar Month",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Calendar Month")
ax.set_ylabel("Combined Revenue Across Years ($)")

ax.yaxis.set_major_formatter(
    StrMethodFormatter("${x:,.0f}")
)

save_chart(fig, "05_seasonal_sales.png")

# ======================================================
# 13. CHART 6 - QUARTERLY REVENUE
# ======================================================

fig, ax = plt.subplots(figsize=(13, 6))

ax.bar(
    quarterly["period"],
    quarterly["revenue"],
    color=BLUE
)

ax.set_title(
    "RetailLens | Quarterly Revenue Performance",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Quarter")
ax.set_ylabel("Sales Revenue ($)")

ax.tick_params(
    axis="x",
    rotation=45
)

ax.yaxis.set_major_formatter(
    StrMethodFormatter("${x:,.0f}")
)

save_chart(fig, "06_quarterly_revenue.png")

# ======================================================
# 14. CHART 7 - YEAR-OVER-YEAR GROWTH
# ======================================================

growth = annual.dropna(
    subset=["revenue_growth_pct"]
)

fig, ax = plt.subplots(figsize=(10, 6))

colors = np.where(
    growth["revenue_growth_pct"] >= 0,
    GREEN,
    RED
)

bars = ax.bar(
    growth["order_year"].astype(str),
    growth["revenue_growth_pct"],
    color=colors,
    width=0.6
)

ax.bar_label(
    bars,
    fmt="%.2f%%",
    padding=5
)

ax.axhline(
    0,
    color=GREY,
    linewidth=1
)

ax.set_title(
    "RetailLens | Year-over-Year Revenue Growth",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Year")
ax.set_ylabel("Revenue Growth (%)")

ax.margins(y=0.20)

save_chart(fig, "07_annual_revenue_growth.png")

# ======================================================
# 15. IDENTIFY KEY BUSINESS FINDINGS
# ======================================================

best_year = annual.loc[
    annual["revenue"].idxmax()
]

best_month = monthly.loc[
    monthly["revenue"].idxmax()
]

worst_month = monthly.loc[
    monthly["revenue"].idxmin()
]

best_profit_month = monthly.loc[
    monthly["profit"].idxmax()
]

worst_profit_month = monthly.loc[
    monthly["profit"].idxmin()
]

best_season = seasonal.loc[
    seasonal["revenue"].idxmax()
]

best_quarter = quarterly.loc[
    quarterly["revenue"].idxmax()
]

summary = {
    "best_revenue_year": int(
        best_year["order_year"]
    ),

    "best_year_revenue": round(
        float(best_year["revenue"]), 2
    ),

    "best_revenue_month": str(
        best_month["order_year_month"]
    ),

    "best_month_revenue": round(
        float(best_month["revenue"]), 2
    ),

    "lowest_revenue_month": str(
        worst_month["order_year_month"]
    ),

    "lowest_month_revenue": round(
        float(worst_month["revenue"]), 2
    ),

    "most_profitable_month": str(
        best_profit_month["order_year_month"]
    ),

    "highest_monthly_profit": round(
        float(best_profit_month["profit"]), 2
    ),

    "least_profitable_month": str(
        worst_profit_month["order_year_month"]
    ),

    "lowest_monthly_profit": round(
        float(worst_profit_month["profit"]), 2
    ),

    "strongest_calendar_month": str(
        best_season["month_name"]
    ),

    "strongest_calendar_month_revenue": round(
        float(best_season["revenue"]), 2
    ),

    "best_quarter": str(
        best_quarter["period"]
    ),

    "best_quarter_revenue": round(
        float(best_quarter["revenue"]), 2
    ),

    "loss_making_months": int(
        (monthly["profit"] < 0).sum()
    ),

    "total_observed_months": int(
        len(monthly)
    ),

    "overall_revenue_growth_pct": round(
        float(
            (
                annual["revenue"].iloc[-1]
                / annual["revenue"].iloc[0]
                - 1
            ) * 100
        ),
        2
    )
}

with open(
    REPORT_DIR / "sales_analysis_summary.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(summary, file, indent=4)

# ======================================================
# 16. VALIDATE ANALYTICAL TOTALS
# ======================================================

assert np.isclose(
    annual["revenue"].sum(),
    df["sales"].sum(),
    rtol=0,
    atol=0.01
)

assert np.isclose(
    monthly["profit"].sum(),
    df["profit"].sum(),
    rtol=0,
    atol=0.01
)

# ======================================================
# 17. PRINT FINAL RESULTS
# ======================================================

print("\n" + "=" * 65)
print("KEY BUSINESS FINDINGS")
print("=" * 65)

for name, value in summary.items():

    print(
        name.replace("_", " ").title(),
        ":",
        value
    )

print("\nFinancial reconciliation: PASSED")

print("\nReports saved to:", REPORT_DIR)
print("Charts saved to:", IMAGE_DIR)

print("\nSALES ANALYSIS COMPLETED SUCCESSFULLY")
