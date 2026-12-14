
import pandas as pd
from common import PROCESSED

path = PROCESSED / "transactions_cleaned_review.csv"

if not path.exists():
    raise FileNotFoundError("Run 02_clean.py first.")

df = pd.read_csv(path)

RULES = {
    "Groceries": [
        "grocery", "supermarket", "bigbasket",
        "vegetable", "dmart", "reliance smart"
    ],

    "Dining": [
        "restaurant", "cafe", "coffee",
        "swiggy", "zomato"
    ],

    "Healthcare": [
        "medical", "pharmacy", "hospital",
        "doctor", "medicine", "apollo"
    ],

    "Transport": [
        "fuel", "petrol", "diesel", "uber",
        "ola", "metro", "bus", "travel"
    ],

    "Utilities": [
        "electricity", "water bill",
        "water department", "electricity board",
        "gas bill", "broadband", "recharge"
    ],

    "Rent": [
        "rent", "landlord", "house owner"
    ],

    "Entertainment": [
        "movie", "cinema", "netflix",
        "spotify", "bookmyshow", "music"
    ],

    "Shopping": [
        "amazon", "flipkart", "clothing",
        "shopping", "myntra", "retail purchase"
    ],

    "Education": [
        "course", "tuition", "college", "books"
    ]
}


def infer_category(description, merchant=""):
    description = str(description).lower()
    merchant = str(merchant).lower()

    text = f"{description} {merchant}"

    # Check known categories using descriptions and merchants
    for category, keywords in RULES.items():
        if any(keyword in text for keyword in keywords):
            return category

    # Do not infer a category from a generic subscription
    # unless its merchant is recognised.
    return "Uncategorised"


if "MERCHANT" not in df.columns:
    df["MERCHANT"] = ""

# Preserve original category before inference
if "CATEGORY_ORIGINAL" not in df.columns:
    df["CATEGORY_ORIGINAL"] = df["CATEGORY"]

existing = (
    df["CATEGORY"]
    .fillna("")
    .astype(str)
    .str.strip()
)

# Only infer missing or uncategorised categories
mask = (
    existing.eq("") |
    existing.str.lower().eq("uncategorised")
)

inferred = df.apply(
    lambda row: infer_category(
        row.get("DESCRIPTION", ""),
        row.get("MERCHANT", "")
    ),
    axis=1
)

df.loc[mask, "CATEGORY"] = inferred[mask]

# Save categorisation review file
output_path = PROCESSED / "transactions_categorized_review.csv"

df.to_csv(output_path, index=False)

print("\nUpdated category distribution:")
print(df["CATEGORY"].value_counts(dropna=False))

print("\nNewly categorised transactions:",
      (mask & df["CATEGORY"].ne("Uncategorised")).sum())

print("\nRemaining uncategorised transactions:",
      (df["CATEGORY"] == "Uncategorised").sum())

print("\nSaved:", output_path)
