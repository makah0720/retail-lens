# RetailLens Data Dictionary

Total variables: 40

Each row in the analytical dataset represents an order transaction line.

| Column | Data type | Description | Source |
|---|---|---|---|
| row_id | int64 | Unique transaction line identifier | Original dataset |
| order_id | string | Identifier of a customer order | Original dataset |
| order_date | datetime64[us] | Date when the order was placed | Original dataset |
| ship_date | datetime64[us] | Date when the order was shipped | Original dataset |
| ship_mode | str | Shipping method used | Original dataset |
| customer_id | string | Unique customer identifier | Original dataset |
| customer_name | str | Customer full name | Original dataset |
| segment | str | Customer market segment | Original dataset |
| country_region | str | Country or geographical market | Original dataset |
| city | str | Customer city | Original dataset |
| state_province | str | Customer state or province | Original dataset |
| postal_code | string | Postal identifier stored as text | Original dataset |
| region | str | Business sales region | Original dataset |
| product_id | string | Original source product identifier | Original dataset |
| category | str | Main product category | Original dataset |
| sub_category | str | Product subcategory | Original dataset |
| product_name | str | Product description or name | Original dataset |
| sales | float64 | Recorded transaction revenue | Original dataset |
| quantity | int64 | Number of units purchased | Original dataset |
| discount | float64 | Discount fraction between zero and one | Original dataset |
| profit | float64 | Recorded transaction profit or loss | Original dataset |
| product_key | string | Analytical key based on product ID and name | Derived |
| is_returned | bool | Whether the order is marked as returned | Derived |
| order_year | int64 | Calendar year of the order | Derived |
| order_month | int64 | Numerical month from 1 to 12 | Derived |
| order_month_name | str | Name of the order month | Derived |
| order_year_month | str | Order period in YYYY-MM format | Derived |
| order_quarter | str | Calendar quarter from Q1 to Q4 | Derived |
| order_day_of_week | str | Name of the order weekday | Derived |
| order_day_number | int64 | Weekday number, Monday equals 1 | Derived |
| shipping_days | int64 | Days between order and shipping dates | Derived |
| shipping_band | str | Categorised shipping duration | Derived |
| profit_margin_pct | float64 | Transaction profit divided by sales times 100 | Derived |
| sales_per_unit | float64 | Sales revenue per unit purchased | Derived |
| profit_per_unit | float64 | Profit or loss per unit purchased | Derived |
| estimated_cost | float64 | Implied cost calculated as sales minus profit | Derived |
| is_loss_making | bool | Whether transaction profit is negative | Derived |
| profit_status | str | Profitable, loss making or break even | Derived |
| is_discounted | bool | Whether a discount was applied | Derived |
| discount_band | str | Categorised discount level | Derived |
