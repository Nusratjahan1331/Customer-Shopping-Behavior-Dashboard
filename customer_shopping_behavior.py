import os
import pandas as pd

# ------------------------------------------------------------
# 1. Load the data
#    The CSV must be in the same folder as this script.
# ------------------------------------------------------------
base_dir = os.path.dirname(os.path.abspath(__file__))
file_path = os.path.join(base_dir, "customer_shopping_behavior.csv")

if not os.path.exists(file_path):
    raise FileNotFoundError(
        f"CSV file not found at: {file_path}\n"
        "Put customer_shopping_behavior.csv in the same folder as this script."
    )

try:
    df = pd.read_csv(file_path)
except UnicodeDecodeError:
    # Fallback for CSV files saved with a different encoding
    df = pd.read_csv(file_path, encoding="latin-1")

print("Shape (rows, columns):", df.shape)

# ------------------------------------------------------------
# 2. Initial look at the data
# ------------------------------------------------------------
print("\nFirst 5 rows:")
print(df.head())

print("\nSummary statistics:")
print(df.describe(include="all"))

print("\nMissing values (before cleaning):")
print(df.isnull().sum())

# ------------------------------------------------------------
# 3. Standardize column names
#    "Purchase Amount (USD)" -> "purchase_amount_(usd)" -> "purchase_amount"
# ------------------------------------------------------------
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
df = df.rename(columns={"purchase_amount_(usd)": "purchase_amount"})

print("\nUpdated column names:")
print(df.columns.tolist())

# ------------------------------------------------------------
# 4. Fill missing review_rating values with the category-wise median
# ------------------------------------------------------------
df["review_rating"] = df.groupby("category")["review_rating"].transform(
    lambda x: x.fillna(x.median())
)

print("\nMissing values in review_rating (after fill):",
      df["review_rating"].isnull().sum())

# ------------------------------------------------------------
# 5. Create the age_group column (4 equal-sized groups by age)
# ------------------------------------------------------------
age_labels = ["Young_Adult", "Adult", "Middle_Aged", "Senior"]
df["age_group"] = pd.qcut(df["age"], q=4, labels=age_labels)

print("\nAge group sample:")
print(df[["age", "age_group"]].head(10))

# ------------------------------------------------------------
# 6. Create the purchase_frequency_days column
# ------------------------------------------------------------
frequency_mapping = {
    "Weekly": 7,
    "Fortnightly": 14,
    "Bi-Weekly": 14,
    "Monthly": 30,
    "Quarterly": 90,
    "Every 3 Months": 90,
    "Annually": 365,
}

df["frequency_of_purchases"] = df["frequency_of_purchases"].str.strip()
df["purchase_frequency_days"] = (
    df["frequency_of_purchases"].map(frequency_mapping).astype("Int64")
)

unmapped = df.loc[df["purchase_frequency_days"].isnull(), "frequency_of_purchases"].unique()
if len(unmapped) > 0:
    print("\nWarning: these values are missing from the mapping:", unmapped)

print("\nPurchase frequency sample:")
print(df[["frequency_of_purchases", "purchase_frequency_days"]].head(10))

# ------------------------------------------------------------
# 7. Drop the promo_code_used column
# ------------------------------------------------------------
if "promo_code_used" in df.columns:
    df = df.drop(columns=["promo_code_used"])
    print("\npromo_code_used column removed.")
else:
    print("\npromo_code_used column not found.")

print("\nRemaining columns:")
print(df.columns.tolist())

# ------------------------------------------------------------
# 8. Final check and save (in the same folder as this script)
# ------------------------------------------------------------
print("\nMissing values (after cleaning):")
print(df.isnull().sum())

output_path = os.path.join(base_dir, "cleaned_customer_shopping.csv")
df.to_csv(output_path, index=False)

print("\nCleaned file saved to:", output_path)
print("Data cleaning completed successfully!")

from sqlalchemy import create_engine
from sqlalchemy.engine import URL

url = URL.create(
    drivername="postgresql+psycopg2",
    username="postgres",
    password="nusratjahan3122",
    host="localhost",
    port=5432,
    database="customer_behavior",
)
engine = create_engine(url)

# Test the connection before loading data
with engine.connect() as conn:
    print("Connected to PostgreSQL successfully!")

# Load cleaned data
df.to_sql("cleaned_data", con=engine, if_exists="replace", index=False)

print("Data successfully loaded into PostgreSQL!")