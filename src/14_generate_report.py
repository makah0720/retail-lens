
from pathlib import Path
import json
import math

# ======================================================
# 1. PROJECT CONFIGURATION
# ======================================================

BASE_DIR = Path(__file__).resolve().parents[1]

REPORT_DIR = BASE_DIR / "reports/analytics"
DOCS_DIR = BASE_DIR / "docs"
IMAGE_DIR = BASE_DIR / "images/eda"

DOCS_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("RETAILLENS - EXECUTIVE REPORT GENERATOR")
print("=" * 65)

# ======================================================
# 2. LOAD ANALYTICAL REPORTS
# ======================================================

def load_report(filename):

    path = REPORT_DIR / filename

    if not path.exists():
        raise FileNotFoundError(
            f"Required report not found: {path}"
        )

    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    print("Report loaded:", filename)

    return data


kpi = load_report("business_kpis.json")

sales = load_report(
    "sales_analysis_summary.json"
)

product = load_report(
    "product_analysis_summary.json"
)

discount = load_report(
    "discount_analysis_summary.json"
)

customer = load_report(
    "customer_analysis_summary.json"
)

regional = load_report(
    "regional_analysis_summary.json"
)

operations = load_report(
    "operations_analysis_summary.json"
)

# ======================================================
# 3. VALIDATE CROSS-REPORT CONSISTENCY
# ======================================================

assert (
    kpi["total_orders"] ==
    operations["total_orders"]
)

assert (
    kpi["returned_orders"] ==
    operations["returned_orders"]
)

assert (
    kpi["total_customers"] ==
    customer["total_customers"]
)

assert (
    kpi["analytical_products"] ==
    product["total_products"]
)

assert (
    sum(customer["segment_distribution"].values())
    == customer["total_customers"]
)

assert math.isclose(
    kpi["total_profit"],
    discount["discounted_profit"]
    + discount["non_discounted_profit"],
    rel_tol=0,
    abs_tol=0.02
)

assert math.isclose(
    kpi["sales_associated_with_returned_orders"],
    operations["returned_order_revenue"],
    rel_tol=0,
    abs_tol=0.01
)

print("\nCross-report validation: PASSED")

# ======================================================
# 4. FORMATTING HELPERS
# ======================================================

def money(value):
    return f"${value:,.2f}"


def percentage(value):
    return f"{value:,.2f}%"


def number(value):
    return f"{value:,}"


# ======================================================
# 5. CALCULATE ADDITIONAL INSIGHTS
# ======================================================

champion_revenue_share = (
    customer["champion_customer_revenue"]
    / kpi["total_revenue"] * 100
)

at_risk_customer_share = (
    customer["at_risk_and_cannot_lose_customers"]
    / customer["total_customers"] * 100
)

at_risk_revenue_share = (
    customer["historical_revenue_from_at_risk_customers"]
    / kpi["total_revenue"] * 100
)

# ======================================================
# 6. BUILD EXECUTIVE REPORT
# ======================================================

sections = []

sections.append(
    "# RetailLens\n"
    "## Retail Sales and Profitability Intelligence\n\n"
    "**Executive Business Intelligence Report**\n\n"
    "**Author:** Makaita Leslie Mugadza\n\n"
    "**Dataset:** Sample Superstore\n\n"
    "**Analysis period:** 2023-2026\n"
)

sections.append(f"""
## 1. Executive Summary

RetailLens is an end-to-end business intelligence
project developed to investigate retail sales,
profitability, customer behaviour, geographical
performance and operational efficiency.

The project analysed 10,194 retail transaction
lines representing {number(kpi['total_orders'])}
orders and {number(kpi['total_customers'])}
customers.

Total recorded revenue amounted to
{money(kpi['total_revenue'])}, while total profit
was {money(kpi['total_profit'])}.

The analysis identified significant profitability
challenges associated with discounting, selected
products, customer groups and geographical markets.

The findings provide a basis for investigating
improvements in pricing, customer engagement,
inventory prioritisation and operational performance.
""")

sections.append(f"""
## 2. Executive Performance Indicators

| Performance indicator | Result |
|---|---:|
| Total revenue | {money(kpi['total_revenue'])} |
| Total profit | {money(kpi['total_profit'])} |
| Profit margin | {percentage(kpi['profit_margin_pct'])} |
| Total orders | {number(kpi['total_orders'])} |
| Total customers | {number(kpi['total_customers'])} |
| Analytical products | {number(kpi['analytical_products'])} |
| Units sold | {number(kpi['total_units_sold'])} |
| Average order value | {money(kpi['average_order_value'])} |
| Repeat purchase rate | {percentage(kpi['repeat_purchase_rate_pct'])} |
| Order return rate | {percentage(kpi['return_rate_pct'])} |
| Average shipping duration | {kpi['average_order_shipping_days']} days |
""")

sections.append(f"""
## 3. Sales and Revenue Performance

Revenue increased by
{percentage(sales['overall_revenue_growth_pct'])}
between the first and final observed years.

The highest-revenue year was
{sales['best_revenue_year']}, generating
{money(sales['best_year_revenue'])}.

The strongest individual month was
{sales['best_revenue_month']}, with revenue of
{money(sales['best_month_revenue'])}.

The strongest calendar month across the observation
period was {sales['strongest_calendar_month']}.

The business recorded
{sales['loss_making_months']} loss-making months
out of {sales['total_observed_months']} observed months.

### Recommendation

Investigate seasonal demand patterns and prepare
inventory and operational resources ahead of
historically strong sales periods.

Monitor revenue growth alongside profit margins.

![Monthly Revenue](../images/eda/02_monthly_revenue.png)

![Annual Profit Margin](../images/eda/04_annual_profit_margin.png)
""")

sections.append(f"""
## 4. Product Profitability

The analysis identified
{number(product['loss_making_products'])}
loss-making analytical products, representing
{percentage(product['loss_making_product_pct'])}
of the product portfolio.

Their combined net losses amounted to
{money(product['total_net_losses_from_loss_making_products'])}.

The most profitable category was
{product['most_profitable_category']}, generating
{money(product['highest_category_profit'])}
in profit.

The least profitable subcategory was
{product['least_profitable_subcategory']},
with a net profit of
{money(product['lowest_subcategory_profit'])}.

The top 20% of products generated
{percentage(product['revenue_share_from_top_20_pct_products'])}
of total revenue.

### Recommendation

Prioritise investigation of the
{product['high_revenue_loss_making_products']}
high-revenue but unprofitable products.

Review pricing, discount practices and procurement
costs before making product discontinuation decisions.

Use revenue concentration and profitability
together when planning inventory.

![Subcategory Profitability](../images/eda/10_subcategory_profitability.png)

![Product Revenue Concentration](../images/eda/15_product_pareto_analysis.png)
""")

sections.append(f"""
## 5. Discount Strategy

Discounted transactions generated revenue of
{money(discount['discounted_sales'])}, but recorded
net profit of {money(discount['discounted_profit'])}.

The profit margin on discounted transactions was
{percentage(discount['discounted_profit_margin_pct'])},
compared with
{percentage(discount['non_discounted_profit_margin_pct'])}
for non-discounted transactions.

Discounts above 40% recorded combined net profit
of {money(discount['high_discount_total_profit'])}.

The Pearson correlation between discounts and
transaction profit margins was
{discount['correlation_discount_profit_margin']}.

This indicates a strong negative linear
relationship, but does not independently establish
causation.

### Recommendation

Investigate product-specific discount limits,
minimum profit margins and approval requirements
for unusually large discounts.

Evaluate proposed changes through controlled pilots
rather than assuming that all discounts are harmful.

![Discount Profit Margin](../images/eda/17_discount_profit_margin.png)

![Discount Heatmap](../images/eda/22_subcategory_discount_heatmap.png)
""")

sections.append(f"""
## 6. Customer Intelligence

RFM analysis classified
{number(customer['total_customers'])} customers
into {customer['customer_segments']} segments.

The Champions segment contained
{customer['champion_customers']} customers and
generated {money(customer['champion_customer_revenue'])}
in revenue.

This represents approximately
{percentage(champion_revenue_share)}
of total business revenue.

A further
{customer['at_risk_and_cannot_lose_customers']}
customers were classified as At Risk or Cannot Lose Them.

These customers represent
{percentage(at_risk_customer_share)}
of the customer base and historically generated
{money(customer['historical_revenue_from_at_risk_customers'])},
equivalent to
{percentage(at_risk_revenue_share)}
of total recorded revenue.

### Recommendation

Investigate targeted loyalty and re-engagement
campaigns for valuable customer segments.

Incorporate customer profitability into campaign
decisions to avoid excessive discounting.

RFM classifications are rule-based indicators,
not confirmed customer churn predictions.

![Customer Segments](../images/eda/23_customer_segments.png)

![Customer RFM Matrix](../images/eda/26_rfm_heatmap.png)
""")

sections.append(f"""
## 7. Regional Performance

The analysis covered
{regional['countries_analysed']} countries,
{regional['regions_analysed']} regions and
{regional['state_province_locations_analysed']}
state or province locations.

The highest-revenue region was
{regional['highest_revenue_region']}, generating
{money(regional['highest_regional_revenue'])}.

The most profitable region was
{regional['most_profitable_region']}, with profit of
{money(regional['highest_regional_profit'])}.

The least profitable region was
{regional['least_profitable_region']}, recording
{money(regional['lowest_regional_profit'])}
in profit.

A total of {regional['loss_making_states']}
state and province locations recorded net losses.

Their combined net losses amounted to
{money(regional['net_losses_from_loss_making_states'])}.

### Recommendation

Investigate regional differences in pricing,
discount practices, product mix and operating costs.

Review loss-making geographical markets before
committing additional resources to expansion.

![State Profitability](../images/eda/32_state_profitability.png)

![Regional Category Profit Margins](../images/eda/35_regional_category_heatmap.png)
""")

sections.append(f"""
## 8. Operational Performance

The average recorded time until shipment was
{operations['average_shipping_days']} days.

A total of {operations['slow_shipping_orders']}
orders took more than five days to ship.

This represents
{percentage(operations['slow_shipping_rate_pct'])}
of all orders.

The overall order return rate was
{percentage(operations['return_rate_pct'])}.

The return rate for orders shipped within five days
was {percentage(operations['regular_shipping_return_rate_pct'])},
compared with
{percentage(operations['slow_shipping_return_rate_pct'])}
for slower orders.

The difference was
{operations['shipping_return_rate_difference_pp']}
percentage points.

Revenue associated with returned orders amounted to
{money(operations['returned_order_revenue'])}.

### Recommendation

Investigate return reasons, product quality,
packaging and customer expectations.

Monitor shipping durations, but do not assume
that slower shipment is the primary cause of returns.

![Shipping Method Performance](../images/eda/40_shipping_method_speed.png)

![Shipping and Returns](../images/eda/46_slow_shipping_returns.png)
""")

sections.append("""
## 9. Recommended Management Action Plan

| Priority | Action | Suggested performance measure |
|---|---|---|
| High | Review heavy discount practices | Profit margin by discount band |
| High | Investigate loss-making products | Product-level net profit |
| High | Review underperforming geographical markets | Regional profit margin |
| High | Investigate high-value inactive customers | Re-engagement and repeat orders |
| Medium | Investigate high-return product groups | Order return rate |
| Medium | Improve seasonal inventory planning | Stock availability |
| Medium | Monitor shipping performance | Average days until shipment |

These priorities are proposed analytical
recommendations, not measured intervention outcomes.
""")

sections.append("""
## 10. Methodology and Data Quality

The project applied the following methods:

- Data profiling and quality auditing.
- Automated data cleaning and validation.
- Product identifier disambiguation.
- Feature engineering.
- Financial reconciliation.
- Automated regression testing.
- Descriptive statistical analysis.
- Correlation analysis.
- Pareto analysis.
- RFM customer segmentation.
- Geographical and operational analysis.

The preparation pipeline preserved the original
transaction count and financial totals.

The enriched dataset contains 40 variables,
including 17 features created during the
feature engineering stage.

Twenty automated data quality tests were
implemented and passed during development.

## 11. Analytical Limitations

- The dataset is sample retail data rather than
  independently verified company records.
- The observation period includes future-dated
  records relative to the development date.
- Correlation does not establish causation.
- RFM segmentation does not predict customer churn.
- Recorded returns apply to orders, not individual
  products within those orders.
- Revenue associated with returns does not
  establish actual refund amounts.
- Shipping duration measures time until shipment,
  not delivery time.
- Discount, shipping and customer segmentation
  thresholds were selected for analytical purposes.
- Potential financial improvements require
  further investigation and controlled testing.

## 12. Conclusion

RetailLens demonstrates how an automated analytical
pipeline can transform retail transaction data into
decision-support information.

The findings highlight opportunities to investigate
discount management, product profitability,
customer engagement and regional performance.

The next development phase will implement a
relational database and SQL analytics layer,
followed by interactive Power BI dashboards.
""")

# ======================================================
# 7. SAVE EXECUTIVE REPORT
# ======================================================

report_path = (
    DOCS_DIR / "executive_business_report.md"
)

report_path.write_text(
    "\n\n".join(sections),
    encoding="utf-8"
)

# ======================================================
# 8. VERIFY REPORT CHART REFERENCES
# ======================================================

import re

report_content = report_path.read_text(
    encoding="utf-8"
)

references = re.findall(
    r"!\[[^\]]*\]\(([^)]+)\)",
    report_content
)

missing_images = []

for reference in references:

    image_path = (
        report_path.parent / reference
    ).resolve()

    if not image_path.exists():
        missing_images.append(reference)

if missing_images:

    raise FileNotFoundError(
        f"Missing report charts: {missing_images}"
    )

# ======================================================
# 9. GENERATE CONSOLIDATED JSON
# ======================================================

consolidated = {
    "executive_kpis": kpi,
    "sales_analysis": sales,
    "product_analysis": product,
    "discount_analysis": discount,
    "customer_analysis": customer,
    "regional_analysis": regional,
    "operations_analysis": operations
}

with open(
    REPORT_DIR / "consolidated_business_intelligence.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        consolidated,
        file,
        indent=4,
        allow_nan=False
    )

print("\nChart reference validation: PASSED")

print("Charts included:", len(references))

print("\nGenerated executive report:")
print(report_path)

print("\nConsolidated JSON report generated.")

print("\n" + "=" * 65)
print("EXECUTIVE REPORT COMPLETED SUCCESSFULLY")
print("=" * 65)
