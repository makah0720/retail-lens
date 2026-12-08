
from pathlib import Path
import pandas as pd

# Locate the project directory
BASE_DIR = Path(__file__).resolve().parents[1]

# Locate the dataset
FILE_PATH = BASE_DIR / "data/raw/sample_-_superstore.xls"

# Open the Excel workbook
workbook = pd.ExcelFile(FILE_PATH, engine="xlrd")

print("=" * 60)
print("RETAILLENS - DATA INSPECTION")
print("=" * 60)

print("\nDataset:", FILE_PATH.name)
print("\nAvailable worksheets:", workbook.sheet_names)

# Inspect each worksheet
for sheet in workbook.sheet_names:

    df = pd.read_excel(workbook, sheet_name=sheet)

    print("\n" + "=" * 60)
    print("Worksheet:", sheet)
    print("=" * 60)

    print("Number of rows:", df.shape[0])
    print("Number of columns:", df.shape[1])

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nFirst five records:")
    print(df.head().to_string(index=False))

print("\nData inspection completed successfully.")
