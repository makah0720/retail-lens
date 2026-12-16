# RetailLens

## Retail Sales & Profitability Intelligence System

RetailLens is an end-to-end business intelligence project that transforms retail transaction data into actionable insights through automated data preparation, statistical analysis, customer segmentation and business performance reporting.

## Project Overview

The project investigates retail sales performance, product profitability, discount effectiveness, customer purchasing behaviour, geographical performance and operational efficiency using the Sample Superstore dataset.

The objective is to demonstrate how data science and business intelligence techniques can support evidence-based business decisions.

## Executive Performance Summary

| Business metric | Result |
|---|---:|
| Total revenue | $2,326,534.35 |
| Total profit | $292,296.81 |
| Overall profit margin | 12.56% |
| Transaction records | 10,194 |
| Unique orders | 5,111 |
| Unique customers | 804 |
| Analytical products | 1,894 |
| Units sold | 38,654 |
| Average order value | $455.20 |
| Revenue growth across observed years | 50.91% |
| Repeat purchase rate | 98.51% |
| Order return rate | 5.79% |
| Average time until shipment | 3.96 days |

## Key Business Findings

### 1. Sales Performance

Revenue increased by 50.91% between 2023 and 2026 in the sample dataset. November was the strongest calendar month across the observed years.

### 2. Product Profitability

304 analytical products recorded negative net profit, with combined net losses of $77,634.

Technology was the most profitable category, while Tables was the least profitable subcategory.

### 3. Revenue Concentration

Approximately 22.54% of products accounted for at least 80% of total recorded revenue, highlighting the importance of product prioritisation.

### 4. Discount Effectiveness

Discounted transactions recorded an aggregate profit margin of -2.82%, compared with 29.56% for non-discounted transactions.

Discounts above 40% were associated with combined net losses of $100,029.73.

### 5. Customer Intelligence

RFM analysis classified 804 customers into eight customer segments.

164 customers were classified as At Risk or Cannot Lose Them, representing $619,947.88 in historical revenue.

### 6. Regional Performance

West was the most profitable region, while Central recorded the lowest regional profit margin.

Twelve state and province locations recorded combined net losses of $98,373.62.

### 7. Operational Performance

912 orders took more than five days to ship. The observed return-rate difference between slower and regular shipments was only 0.29 percentage points.

## Analytical Visualisations

### Monthly Revenue Trend

![Monthly Revenue](images/eda/02_monthly_revenue.png)

### Product Subcategory Profitability

![Product Profitability](images/eda/10_subcategory_profitability.png)

### Product Revenue Concentration

![Pareto Analysis](images/eda/15_product_pareto_analysis.png)

### Discount and Profitability

![Discount Analysis](images/eda/17_discount_profit_margin.png)

### Customer Segmentation

![Customer Segmentation](images/eda/23_customer_segments.png)

### Regional Profitability

![Regional Performance](images/eda/35_regional_category_heatmap.png)

## Technology Stack

### Implemented

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Pytest
- Git and GitHub

### Planned

- PostgreSQL
- SQL
- Power BI
- Dimensional data modelling

## Data Engineering and Quality Assurance

- Automated data inspection and profiling.
- Data quality auditing.
- Standardisation of column names and data types.
- Product identifier disambiguation using deterministic hashing.
- Integration of order return information.
- Creation of 17 analytical features.
- Financial reconciliation.
- Implementation of 20 automated data quality tests.

All 20 automated tests passed during development.

The final analytical dataset contains 40 variables, with the original transaction count and financial totals preserved.

## Project Architecture

Raw Excel Dataset → Data Profiling → Data Cleaning → Feature Engineering → Automated Validation → Exploratory Data Analysis → Executive Reporting

Planned extensions: PostgreSQL → SQL Analytics → Power BI Dashboards

## Repository Structure

- `src/` — Data preparation and analytical Python scripts.
- `tests/` — Automated data quality tests.
- `docs/` — Data dictionary and executive business report.
- `images/eda/` — Analytical visualisations.
- `data/raw/` — Original dataset, maintained locally.
- `data/processed/` — Generated analytical datasets, maintained locally.
- `reports/` — Generated analytical reports, maintained locally.
- `requirements.txt` — Python environment dependencies.

## Reproducing the Analysis

Obtain the Sample Superstore workbook corresponding to this project and place it in `data/raw/sample_-_superstore.xls`.

Dataset resources: https://public.tableau.com/app/resources/sample-data

Create a Python virtual environment and install the required analytical libraries.

Run the scripts in numerical order from 01 to 14.

Run the automated validation tests using:

`python -m pytest tests -v`

The generated datasets, reports and visualisations will be stored in their respective project directories.

The regression tests are specific to the workbook version used during development.

## Project Documentation

- [Data Dictionary](docs/data_dictionary.md)
- [Executive Business Intelligence Report](docs/executive_business_report.md)

## Business Recommendations

- Investigate product-specific discount limits.
- Review pricing and costs for loss-making products.
- Prioritise high-value inventory.
- Develop targeted customer re-engagement strategies.
- Investigate underperforming regional markets.
- Collect detailed return reasons and refund information.
- Improve seasonal demand planning.

## Analytical Limitations

The project uses sample retail data rather than independently verified business records. The dataset includes future-dated observations relative to the development date.

Correlation does not establish causation. RFM segmentation is rule-based and does not predict customer churn. Return records identify returned orders rather than individual returned products.

Financial losses identified across different analytical dimensions may overlap and should not be added together.

## PostgreSQL Data Warehouse

RetailLens includes a PostgreSQL analytical data warehouse
deployed using Docker Compose.

### Database Development Achievements

- Implemented a star schema with one fact table and four dimension tables.
- Successfully loaded and validated 10,194 transaction lines.
- Developed 12 reusable analytical SQL views.
- Implemented advanced SQL using JOINs, CTEs, subqueries and window functions.
- Created nine additional database indexes.
- Investigated query performance using EXPLAIN ANALYZE.
- Reconciled financial calculations between Python and PostgreSQL.
- Resolved floating-point precision discrepancies across 1,894 products.

### Automated Quality Assurance

- 20 Python data quality tests.
- 40 PostgreSQL database tests.
- 60 automated tests passed.
- Zero test failures.

### Database Documentation

- [Database Architecture](docs/database_architecture.md)
- [Data Warehouse Model](docs/database_model.md)

### Development Status

- [x] Project setup and data profiling
- [x] Data cleaning and feature engineering
- [x] Exploratory data analysis
- [x] PostgreSQL data warehouse
- [x] SQL analytical reporting
- [x] Database optimisation
- [x] Automated testing
- [ ] Power BI dashboard development
- [ ] Final portfolio publication



## Author

**Makaita Leslie Mugadza**

Junior Software Developer | Data Science and Systems

University of Zimbabwe

GitHub: https://github.com/makah0720

LinkedIn: https://www.linkedin.com/in/makaita-mugadza-7aa783329/