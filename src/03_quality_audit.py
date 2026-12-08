
from pathlib import Path
import pandas as pd

# Project paths
BASE_DIR = Path(__file__).resolve().parents[1]
FILE_PATH = BASE_DIR / "data/raw/sample_-_superstore.xls"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Load workbook
workbook = pd.ExcelFile(FILE_PATH, engine="xlrd")

orders = pd.read_excel(workbook, sheet_name="Orders")

print("=" * 65)
print("RETAILLENS - DATA QUALITY AUDIT")
print("=" * 65)

# 1. Dataset size
print("\n1. DATASET SIZE")
print("Total rows:", len(orders))
print("Total columns:", len(orders.columns))

# 2. Duplicate records
print("\n2. DUPLICATE CHECKS")
print("Exact duplicate rows:", orders.duplicated().sum())
print("Duplicate Row IDs:",
      orders["Row ID"].duplicated().sum())

# 3. Missing and blank values
print("\n3. MISSING AND BLANK VALUES")
print("Missing values:", orders.isna().sum().sum())

for column in orders.select_dtypes(
    include=["object", "string", "str"]
).columns:

    blank_count = (
        orders[column]
        .astype("string")
        .str.strip()
        .eq("")
        .sum()
    )

    if blank_count > 0:
        print(column, "blank values:", blank_count)

# 4. Date validation
print("\n4. DATE VALIDATION")

order_dates = pd.to_datetime(
    orders["Order Date"], errors="coerce"
)

ship_dates = pd.to_datetime(
    orders["Ship Date"], errors="coerce"
)

print("Earliest order:", order_dates.min())
print("Latest order:", order_dates.max())

print("Invalid order dates:", order_dates.isna().sum())
print("Invalid shipping dates:", ship_dates.isna().sum())

print("Orders shipped before order date:",
      (ship_dates < order_dates).sum())

# 5. Numerical validation
print("\n5. NUMERICAL VALIDATION")

print("Negative sales:",
      (orders["Sales"] < 0).sum())

print("Zero sales:",
      (orders["Sales"] == 0).sum())

print("Invalid quantities:",
      (orders["Quantity"] <= 0).sum())

print("Invalid discounts:",
      ((orders["Discount"] < 0) |
       (orders["Discount"] > 1)).sum())

print("Negative profit records:",
      (orders["Profit"] < 0).sum())

# 6. Customer consistency
print("\n6. CUSTOMER CONSISTENCY")

customer_names = (
    orders.groupby("Customer ID")["Customer Name"]
    .nunique()
)

customer_conflicts = customer_names[customer_names > 1]

print("Unique customer IDs:",
      orders["Customer ID"].nunique())

print("Unique customer names:",
      orders["Customer Name"].nunique())

print("Customer IDs linked to multiple names:",
      len(customer_conflicts))

shared_names = (
    orders.groupby("Customer Name")["Customer ID"]
    .nunique()
)

print("Names shared by multiple customer IDs:",
      (shared_names > 1).sum())

customer_details = orders[
    orders["Customer ID"].isin(customer_conflicts.index)
][["Customer ID", "Customer Name"]].drop_duplicates()

customer_details.to_csv(
    REPORT_DIR / "customer_conflicts.csv",
    index=False
)

# 7. Product consistency
print("\n7. PRODUCT CONSISTENCY")

product_names = (
    orders.groupby("Product ID")["Product Name"]
    .nunique()
)

product_conflicts = product_names[product_names > 1]

print("Unique product IDs:",
      orders["Product ID"].nunique())

print("Unique product names:",
      orders["Product Name"].nunique())

print("Product IDs linked to multiple names:",
      len(product_conflicts))

shared_products = (
    orders.groupby("Product Name")["Product ID"]
    .nunique()
)

print("Product names linked to multiple IDs:",
      (shared_products > 1).sum())

product_details = orders[
    orders["Product ID"].isin(product_conflicts.index)
][["Product ID", "Product Name"]].drop_duplicates()

product_details.to_csv(
    REPORT_DIR / "product_conflicts.csv",
    index=False
)

# 8. Postal code investigation
print("\n8. POSTAL CODE INVESTIGATION")

print("Postal code data type:",
      orders["Postal Code"].dtype)

print("Sample postal codes:")
print(orders["Postal Code"].head(10).to_string(index=False))

# 9. Returns worksheet validation
print("\n9. RETURNS VALIDATION")

if "Returns" in workbook.sheet_names:

    returns = pd.read_excel(
        workbook, sheet_name="Returns"
    )

    print("Return records:", len(returns))

    print("Duplicate return Order IDs:",
          returns["Order ID"].duplicated().sum())

    unmatched = returns[
        ~returns["Order ID"].isin(orders["Order ID"])
    ]

    print("Returns without matching orders:",
          len(unmatched))

    print("Return status values:")
    print(returns["Returned"].value_counts())

else:
    print("Returns worksheet not found.")

# 10. Preliminary business statistics
print("\n10. PRELIMINARY BUSINESS STATISTICS")

print(f"Total sales: ${orders['Sales'].sum():,.2f}")
print(f"Total profit: ${orders['Profit'].sum():,.2f}")
print("Total units sold:", orders["Quantity"].sum())
print("Unique orders:", orders["Order ID"].nunique())
print("Unique customers:", orders["Customer ID"].nunique())

print("\n" + "=" * 65)
print("DATA QUALITY AUDIT COMPLETED")
print("=" * 65)
