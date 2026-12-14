import pandas as pd
from common import load_data, PROCESSED


# Load the original transaction dataset
df = load_data()

# Remove leading/trailing spaces from text columns
for col in ["TRANSACTION_ID", "DESCRIPTION", "CATEGORY", "PAYMENT_METHOD"]:
    df[col] = df[col].astype("string").str.strip()

if "MERCHANT" in df.columns:
    df["MERCHANT"] = df["MERCHANT"].astype("string").str.strip()

# Convert date and amount columns to appropriate data types
df["TRANSACTION_DATE"] = pd.to_datetime(
    df["TRANSACTION_DATE"],
    errors="coerce"
)

df["AMOUNT"] = pd.to_numeric(
    df["AMOUNT"],
    errors="coerce"
)

# Standardize transaction type values
df["TRANSACTION_TYPE"] = (
    df["TRANSACTION_TYPE"]
    .astype("string")
    .str.strip()
    .str.title()
)

# Treat empty category values as missing
df["CATEGORY"] = df["CATEGORY"].replace({
    "": pd.NA,
    "nan": pd.NA,
    "None": pd.NA
})

# Remove exact duplicate rows
before = len(df)
df = df.drop_duplicates()
print("Exact duplicate rows removed:", before - len(df))

# Remove duplicate transaction IDs, keeping the first occurrence
before = len(df)
df = df.drop_duplicates(subset=["TRANSACTION_ID"], keep="first")
print("Duplicate transaction IDs removed:", before - len(df))

# Create data-quality review flags
df["FLAG_INVALID_DATE"] = df["TRANSACTION_DATE"].isna()

df["FLAG_INVALID_AMOUNT"] = (
    df["AMOUNT"].isna() | (df["AMOUNT"] <= 0)
)

df["FLAG_INVALID_TYPE"] = ~df["TRANSACTION_TYPE"].isin([
    "Income",
    "Expense",
    "Refund"
])

df["FLAG_MISSING_CATEGORY"] = df["CATEGORY"].isna()

# Save the cleaned data with review flags.
# This is not yet the final approved dataset.
output_path = PROCESSED / "transactions_cleaned_review.csv"
df.to_csv(output_path, index=False)

print(f"Saved: {output_path}")
print("Review flags before treating data as final.")
print("\nReview flag counts:")
for flag in [
    "FLAG_INVALID_DATE",
    "FLAG_INVALID_AMOUNT",
    "FLAG_INVALID_TYPE",
    "FLAG_MISSING_CATEGORY"
]:
    print(f"{flag}: {int(df[flag].sum())}")

