# RetailLens Data Warehouse Model

## Star Schema

```mermaid
erDiagram

    DIM_CUSTOMER ||--o{ FACT_SALES : purchases
    DIM_PRODUCT ||--o{ FACT_SALES : contains
    DIM_GEOGRAPHY ||--o{ FACT_SALES : location
    DIM_DATE ||--o{ FACT_SALES : order_date
    DIM_DATE ||--o{ FACT_SALES : ship_date

    DIM_CUSTOMER {
        string customer_id PK
        string customer_name
        string segment
    }

    DIM_PRODUCT {
        string product_key PK
        string product_id
        string product_name
        string category
        string sub_category
    }

    DIM_GEOGRAPHY {
        int geography_id PK
        string country_region
        string region
        string state_province
        string city
        string postal_code
    }

    DIM_DATE {
        int date_key PK
        date full_date
        int year
        int quarter
        int month
        string month_name
    }

    FACT_SALES {
        int row_id PK
        string order_id
        string customer_id FK
        string product_key FK
        int geography_id FK
        int order_date_key FK
        int ship_date_key FK
        decimal sales
        decimal profit
        int quantity
        decimal discount
        int shipping_days
        boolean is_returned
    }
```

## Model Description

The RetailLens warehouse implements a dimensional star
schema consisting of one fact table and four dimension tables.

The fact table contains 10,194 sales transaction lines.

The date dimension is referenced twice to support order
date and shipping date analysis.

The diagram represents the principal warehouse columns
and relationships rather than every database field.
