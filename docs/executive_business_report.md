# RetailLens
## Retail Sales and Profitability Intelligence

**Executive Business Intelligence Report**

**Author:** Makaita Leslie Mugadza

**Dataset:** Sample Superstore

**Analysis period:** 2023-2026



## 1. Executive Summary

RetailLens is an end-to-end business intelligence
project developed to investigate retail sales,
profitability, customer behaviour, geographical
performance and operational efficiency.

The project analysed 10,194 retail transaction
lines representing 5,111
orders and 804
customers.

Total recorded revenue amounted to
$2,326,534.35, while total profit
was $292,296.81.

The analysis identified significant profitability
challenges associated with discounting, selected
products, customer groups and geographical markets.

The findings provide a basis for investigating
improvements in pricing, customer engagement,
inventory prioritisation and operational performance.



## 2. Executive Performance Indicators

| Performance indicator | Result |
|---|---:|
| Total revenue | $2,326,534.35 |
| Total profit | $292,296.81 |
| Profit margin | 12.56% |
| Total orders | 5,111 |
| Total customers | 804 |
| Analytical products | 1,894 |
| Units sold | 38,654 |
| Average order value | $455.20 |
| Repeat purchase rate | 98.51% |
| Order return rate | 5.79% |
| Average shipping duration | 3.96 days |



## 3. Sales and Revenue Performance

Revenue increased by
50.91%
between the first and final observed years.

The highest-revenue year was
2026, generating
$745,567.53.

The strongest individual month was
2026-11, with revenue of
$118,454.50.

The strongest calendar month across the observation
period was Nov.

The business recorded
2 loss-making months
out of 48 observed months.

### Recommendation

Investigate seasonal demand patterns and prepare
inventory and operational resources ahead of
historically strong sales periods.

Monitor revenue growth alongside profit margins.

![Monthly Revenue](../images/eda/02_monthly_revenue.png)

![Annual Profit Margin](../images/eda/04_annual_profit_margin.png)



## 4. Product Profitability

The analysis identified
306
loss-making analytical products, representing
16.16%
of the product portfolio.

Their combined net losses amounted to
$77,634.00.

The most profitable category was
Technology, generating
$146,543.38
in profit.

The least profitable subcategory was
Tables,
with a net profit of
$-17,753.21.

The top 20% of products generated
77.07%
of total revenue.

### Recommendation

Prioritise investigation of the
130
high-revenue but unprofitable products.

Review pricing, discount practices and procurement
costs before making product discontinuation decisions.

Use revenue concentration and profitability
together when planning inventory.

![Subcategory Profitability](../images/eda/10_subcategory_profitability.png)

![Product Revenue Concentration](../images/eda/15_product_pareto_analysis.png)



## 5. Discount Strategy

Discounted transactions generated revenue of
$1,221,210.56, but recorded
net profit of $-34,421.77.

The profit margin on discounted transactions was
-2.82%,
compared with
29.56%
for non-discounted transactions.

Discounts above 40% recorded combined net profit
of $-100,029.73.

The Pearson correlation between discounts and
transaction profit margins was
-0.8648.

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



## 6. Customer Intelligence

RFM analysis classified
804 customers
into 8 segments.

The Champions segment contained
114 customers and
generated $605,785.31
in revenue.

This represents approximately
26.04%
of total business revenue.

A further
164
customers were classified as At Risk or Cannot Lose Them.

These customers represent
20.40%
of the customer base and historically generated
$619,947.88,
equivalent to
26.65%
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



## 7. Regional Performance

The analysis covered
2 countries,
4 regions and
59
state or province locations.

The highest-revenue region was
West, generating
$739,813.61.

The most profitable region was
West, with profit of
$110,798.82.

The least profitable region was
Central, recording
$39,865.31
in profit.

A total of 12
state and province locations recorded net losses.

Their combined net losses amounted to
$98,373.62.

### Recommendation

Investigate regional differences in pricing,
discount practices, product mix and operating costs.

Review loss-making geographical markets before
committing additional resources to expansion.

![State Profitability](../images/eda/32_state_profitability.png)

![Regional Category Profit Margins](../images/eda/35_regional_category_heatmap.png)



## 8. Operational Performance

The average recorded time until shipment was
3.96 days.

A total of 912
orders took more than five days to ship.

This represents
17.84%
of all orders.

The overall order return rate was
5.79%.

The return rate for orders shipped within five days
was 5.74%,
compared with
6.03%
for slower orders.

The difference was
0.29
percentage points.

Revenue associated with returned orders amounted to
$180,504.28.

### Recommendation

Investigate return reasons, product quality,
packaging and customer expectations.

Monitor shipping durations, but do not assume
that slower shipment is the primary cause of returns.

![Shipping Method Performance](../images/eda/40_shipping_method_speed.png)

![Shipping and Returns](../images/eda/46_slow_shipping_returns.png)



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
