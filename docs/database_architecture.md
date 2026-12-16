# RetailLens — Database Architecture

## Overview

RetailLens uses PostgreSQL as an analytical data warehouse
deployed using Docker Compose. The warehouse supports retail
sales analysis, profitability assessment, customer intelligence
and operational performance reporting.

## Technology Stack

- PostgreSQL 15
- Python
- Docker and Docker Compose
- SQL
- Pytest
- Git and GitHub
- Power BI (planned)

## Database Schemas

| Schema | Purpose |
|---|---|
| staging | Intermediate storage for prepared data |
| warehouse | Dimensional data warehouse |
| analytics | Reusable analytical reporting views |

## Warehouse Structure

| Table | Type | Records |
|---|---|---:|
| staging.orders | Staging | 10,194 |
| warehouse.fact_sales | Fact | 10,194 |
| warehouse.dim_customer | Dimension | 804 |
| warehouse.dim_product | Dimension | 1,894 |
| warehouse.dim_geography | Dimension | 655 |
| warehouse.dim_date | Dimension | 1,464 |

The warehouse follows a star schema. Each record in the
sales fact table represents one transaction line.

## Analytical Reporting Views

The following 12 analytical views were implemented:

- vw_sales_detail
- vw_executive_kpis
- vw_monthly_sales
- vw_annual_sales
- vw_product_performance
- vw_category_performance
- vw_customer_performance
- vw_regional_performance
- vw_discount_performance
- vw_order_performance
- vw_shipping_performance
- vw_customer_rfm

## SQL Techniques

- Filtering and aggregation
- GROUP BY and HAVING
- INNER JOIN and LEFT JOIN
- CASE statements
- Conditional aggregation
- Subqueries
- Common Table Expressions
- Window functions
- Product and customer rankings
- Year-over-year growth
- Running totals and moving averages
- Customer spending quartiles
- Pareto analysis

## Database Optimisation

Nine additional indexes were created, bringing the total
number of fact table indexes to ten.

Query performance was investigated using EXPLAIN ANALYZE
and BUFFERS.

| Returned Orders Benchmark | Execution Time |
|---|---:|
| Before indexing | 13.466 ms |
| After indexing | 0.775 ms |
| Execution time reduction | 94.24% |
| Observed speedup | 17.38x |

These results represent a single benchmarking run.
Repeated measurements would be required to establish
a reliable average performance improvement.

## Financial Precision and Reconciliation

Python and PostgreSQL profitability calculations were
compared across 1,894 analytical products.

Four classification discrepancies were identified as
floating-point precision differences.

Rounding aggregated Python profit values to six decimal
places resolved all four discrepancies.

| Classification | Products |
|---|---:|
| Profitable | 1,584 |
| Loss-making | 304 |
| Break-even | 6 |
| Total | 1,894 |

## Automated Testing

| Testing Metric | Result |
|---|---:|
| Python data quality tests | 20 |
| PostgreSQL database tests | 40 |
| Total tests passed | 60 |
| Failed tests | 0 |
| Pass rate | 100% |
| Execution time | 9.87 seconds |

The automated tests validate data completeness, uniqueness,
referential integrity, financial accuracy, analytical views,
business rules and database indexes.

## Verified Business Metrics

| Metric | Value |
|---|---:|
| Transaction lines | 10,194 |
| Unique orders | 5,111 |
| Customers | 804 |
| Analytical products | 1,894 |
| Total revenue | $2,326,534.35 |
| Total profit | $292,296.81 |
| Profit margin | 12.56% |
| Units sold | 38,654 |
| Returned orders | 296 |
| Return rate | 5.79% |

## Security and Configuration

Database credentials are stored locally using environment
variables. The .env file must not be committed to GitHub.

The .env.example file provides configuration guidance
without exposing actual credentials.

## Conclusion

The PostgreSQL warehouse provides a validated analytical
foundation for RetailLens. The next phase involves
integrating Power BI and developing interactive dashboards.
