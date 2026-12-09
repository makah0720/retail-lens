
from pathlib import Path
import pandas as pd

# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    BASE_DIR / "data/processed/orders_enriched.csv"
)

DOCS_DIR = BASE_DIR / "docs"

DOCS_DIR.mkdir(parents=True, exist_ok=True)

# Load enriched dataset
df = pd.read_csv(
    INPUT_FILE,
    dtype={
        "postal_code": "string",
        "order_id": "string",
        "customer_id": "string",
        "product_id": "string",
        "product_key": "string"
    },
    parse_dates=["order_date", "ship_date"]
)

# Column descriptions
descriptions = {
    "row_id": "Unique transaction line identifier",
    "order_id": "Identifier of a customer order",
    "order_date": "Date when the order was placed",
    "ship_date": "Date when the order was shipped",
    "ship_mode": "Shipping method used",
    "customer_id": "Unique customer identifier",
    "customer_name": "Customer full name",
    "segment": "Customer market segment",
    "country_region": "Country or geographical market",
    "city": "Customer city",
    "state_province": "Customer state or province",
    "postal_code": "Postal identifier stored as text",
    "region": "Business sales region",
    "product_id": "Original source product identifier",
    "category": "Main product category",
    "sub_category": "Product subcategory",
    "product_name": "Product description or name",
    "sales": "Recorded transaction revenue",
    "quantity": "Number of units purchased",
    "discount": "Discount fraction between zero and one",
    "profit": "Recorded transaction profit or loss",
    "product_key": "Analytical key based on product ID and name",
    "is_returned": "Whether the order is marked as returned",
    "order_year": "Calendar year of the order",
    "order_month": "Numerical month from 1 to 12",
    "order_month_name": "Name of the order month",
    "order_year_month": "Order period in YYYY-MM format",
    "order_quarter": "Calendar quarter from Q1 to Q4",
    "order_day_of_week": "Name of the order weekday",
    "order_day_number": "Weekday number, Monday equals 1",
    "shipping_days": "Days between order and shipping dates",
    "shipping_band": "Categorised shipping duration",
    "profit_margin_pct": "Transaction profit divided by sales times 100",
    "sales_per_unit": "Sales revenue per unit purchased",
    "profit_per_unit": "Profit or loss per unit purchased",
    "estimated_cost": "Implied cost calculated as sales minus profit",
    "is_loss_making": "Whether transaction profit is negative",
    "profit_status": "Profitable, loss making or break even",
    "is_discounted": "Whether a discount was applied",
    "discount_band": "Categorised discount level"
}

# Create data dictionary records
records = []

for column in df.columns:

    records.append({
        "column_name": column,
        "data_type": str(df[column].dtype),
        "description": descriptions.get(
            column,
            "Description required"
        ),
        "missing_values": int(
            df[column].isna().sum()
        ),
        "unique_values": int(
            df[column].nunique()
        ),
        "source": (
            "Derived"
            if column in list(descriptions.keys())[21:]
            else "Original dataset"
        )
    })

dictionary = pd.DataFrame(records)

# Save as CSV
output_file = DOCS_DIR / "data_dictionary.csv"

dictionary.to_csv(
    output_file,
    index=False
)

# Create Markdown documentation
markdown_file = DOCS_DIR / "data_dictionary.md"

with open(
    markdown_file,
    "w",
    encoding="utf-8"
) as file:

    file.write("# RetailLens Data Dictionary\n\n")

    file.write(
        f"Total variables: {len(df.columns)}\n\n"
    )

    file.write(
        "Each row in the analytical dataset "
        "represents an order transaction line.\n\n"
    )

    file.write(
        "| Column | Data type | Description | Source |\n"
    )

    file.write(
        "|---|---|---|---|\n"
    )

    for record in records:

        file.write(
            f"| {record['column_name']} "
            f"| {record['data_type']} "
            f"| {record['description']} "
            f"| {record['source']} |\n"
        )

print("=" * 60)
print("RETAILLENS - DATA DICTIONARY")
print("=" * 60)

print("Total variables documented:", len(dictionary))

print("\nGenerated files:")
print(output_file)
print(markdown_file)

print("\nDATA DICTIONARY CREATED SUCCESSFULLY")
