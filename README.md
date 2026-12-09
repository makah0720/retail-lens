# RetailLens — Retail Sales & Profitability Intelligence System

## Overview

RetailLens is an end-to-end business intelligence project designed to transform retail transaction data into actionable insights that support strategic and operational business decisions.

The project combines data preparation, statistical analysis, database management, SQL analytics and interactive dashboards to investigate retail business performance.

## Business Objectives

- Analyse sales revenue and profitability.
- Identify high-performing and underperforming products.
- Investigate customer purchasing behaviour.
- Evaluate the relationship between discounts and profitability.
- Analyse regional sales performance.
- Investigate product returns and shipping performance.
- Develop interactive business intelligence dashboards.
- Provide evidence-based business recommendations.

## Dataset

The project uses the Sample Superstore dataset provided by Tableau.

Initial data profiling identified:

| Metric | Value |
|---|---:|
| Unique transaction row IDs | 10,194 |
| Unique orders | 5,111 |
| Unique customers | 804 |
| Unique product IDs | 1,862 |
| Countries/regions | 2 |
| Sales regions | 4 |
| Product categories | 3 |
| Product subcategories | 17 |
| Returns worksheet records | 296 |

Data source: https://public.tableau.com/app/resources/sample-data

## Technology Stack

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- PostgreSQL
- SQL
- Power BI
- Git and GitHub

## Project Architecture

Raw Excel Data → Data Profiling → Data Cleaning and Validation → Exploratory Data Analysis → PostgreSQL → SQL Analytics → Power BI → Business Recommendations

## Project Structure

- data/raw: Original dataset
- data/processed: Cleaned datasets
- src: Python scripts
- notebooks: Exploratory data analysis
- sql: Database scripts and analytical queries
- dashboard: Power BI dashboard files
- reports: Data quality and analytical reports
- tests: Automated validation tests
- docs: Project documentation
- images: Dashboard screenshots

## Project Roadmap

- [x] Project environment setup
- [x] Dataset acquisition
- [x] Initial data inspection
- [x] Data profiling
- [ ] Data quality audit review
- [ ] Data cleaning and validation
- [ ] Feature engineering
- [ ] Exploratory data analysis
- [ ] PostgreSQL database development
- [ ] SQL business analysis
- [ ] Power BI dashboard development
- [ ] Business recommendations
- [ ] Final project evaluation

## Project Status

## Data Preparation and Validation

The data preparation pipeline successfully processed 10,194 retail transaction records while preserving the original financial totals.

### Data Quality Results

- Original records: 10,194
- Cleaned records: 10,194
- Missing values: 0
- Duplicate row identifiers: 0
- Original product identifiers: 1,862
- Analytical product keys: 1,894
- Unique customers: 804
- Unique orders: 5,111
- Returned orders: 296

### Financial Reconciliation

| Metric | Verified Value |
|---|---:|
| Total Sales | $2,326,534.35 |
| Total Profit | $292,296.81 |
| Units Sold | 38,654 |

### Feature Engineering

Created 17 analytical features covering date-based analysis, profitability, discounts and shipping performance.

The final analytical dataset contains 40 variables.

### Automated Testing

Implemented 20 automated data quality tests using Pytest to validate dataset integrity, financial reconciliation, analytical calculations and business rules.

### Project Status

Phase 1: Project setup and data profiling — Completed.

Phase 2: Data cleaning, validation and feature engineering — Completed.

Phase 3: Exploratory data analysis — In progress..


## Author

Makaita Leslie Mugadza

Junior Software Developer | Data Science and Systems

University of Zimbabwe

- GitHub: https://github.com/makah0720
- LinkedIn: https://www.linkedin.com/in/makaita-mugadza-7aa783329/