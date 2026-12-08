
from pathlib import Path
import pandas as pd

# Define project paths
BASE_DIR = Path(__file__).resolve().parents[1]

FILE_PATH = BASE_DIR / "data/raw/sample_-_superstore.xls"

REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# Open Excel workbook
workbook = pd.ExcelFile(FILE_PATH, engine="xlrd")

print("=" * 60)
print("RETAILLENS - DATA PROFILING REPORT")
print("=" * 60)

print("\nAvailable worksheets:", workbook.sheet_names)

# Identify Orders worksheet
orders_sheet = next(
    (
        sheet for sheet in workbook.sheet_names
        if sheet.strip().lower() == "orders"
    ),
    None
)

if orders_sheet is None:
    raise ValueError("Orders worksheet not found.")

# Load Orders worksheet
df = pd.read_excel(workbook, sheet_name=orders_sheet)

# 1. Dataset dimensions
print("\n1. DATASET DIMENSIONS")

print("Number of rows:", df.shape[0])
print("Number of columns:", df.shape[1])

# 2. Column names
print("\n2. COLUMN NAMES")

for column in df.columns:
    print(column)

# 3. Data types
print("\n3. DATA TYPES")

print(df.dtypes)

# 4. Missing values
print("\n4. MISSING VALUES")

print(df.isna().sum())

print("\nTotal missing values:",
      df.isna().sum().sum())

# 5. Duplicate records
print("\n5. DUPLICATE RECORDS")

print("Exact duplicate rows:",
      df.duplicated().sum())

# 6. Unique values
print("\n6. UNIQUE VALUES")

for column in [
    "Order ID",
    "Customer ID",
    "Product ID",
    "Category",
    "Region"
]:
    if column in df.columns:
        print(column, ":", df[column].nunique())

# 7. Numerical statistics
print("\n7. DESCRIPTIVE STATISTICS")

print(df.describe().to_string())

# 8. Date range
print("\n8. ORDER DATE RANGE")

if "Order Date" in df.columns:

    dates = pd.to_datetime(
        df["Order Date"],
        errors="coerce"
    )

    print("Earliest order:", dates.min())
    print("Latest order:", dates.max())
    print("Missing or invalid dates:", dates.isna().sum())

# 9. Initial quality checks
print("\n9. DATA QUALITY CHECKS")

if "Sales" in df.columns:
    print("Negative sales:", (df["Sales"] < 0).sum())

if "Quantity" in df.columns:
    print("Invalid quantities:", (df["Quantity"] <= 0).sum())

if "Discount" in df.columns:
    print("Invalid discounts:",
          ((df["Discount"] < 0) |
           (df["Discount"] > 1)).sum())

if "Profit" in df.columns:
    print("Loss-making transaction lines:",
          (df["Profit"] < 0).sum())

# 10. Create profiling summary
profile = pd.DataFrame({
    "Column": df.columns,
    "Data_Type": df.dtypes.astype(str).values,
    "Missing_Values": df.isna().sum().values,
    "Missing_Percentage": (
        df.isna().mean() * 100
    ).round(2).values,
    "Unique_Values": df.nunique().values
})

# Save profiling report
output_path = REPORT_DIR / "data_profile.csv"

profile.to_csv(output_path, index=False)

print("\n10. REPORT SAVED")

print(output_path)

print("\nData profiling completed successfully.")
