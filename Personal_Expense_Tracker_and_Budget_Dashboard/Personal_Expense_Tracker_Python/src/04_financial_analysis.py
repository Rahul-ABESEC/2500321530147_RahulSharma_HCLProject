
import pandas as pd
from common import PROCESSED, OUTPUTS

path = PROCESSED / "transactions_categorized_review.csv"

if not path.exists():
    raise FileNotFoundError("Run 03_categorize.py first.")

df = pd.read_csv(path)

# Convert columns
df["TRANSACTION_DATE"] = pd.to_datetime(
    df["TRANSACTION_DATE"], errors="coerce"
)
df["AMOUNT"] = pd.to_numeric(
    df["AMOUNT"], errors="coerce"
)

# Separate transaction types
income = df.loc[
    df["TRANSACTION_TYPE"] == "Income", "AMOUNT"
].sum()

expenses = df.loc[
    df["TRANSACTION_TYPE"] == "Expense", "AMOUNT"
].sum()

refunds = df.loc[
    df["TRANSACTION_TYPE"] == "Refund", "AMOUNT"
].sum()

# Financial KPIs
net_spending = expenses - refunds
net_savings = income - net_spending

print("\n===== FINANCIAL SUMMARY =====")
print(f"Total Income:   ₹{income:,.2f}")
print(f"Total Expenses: ₹{expenses:,.2f}")
print(f"Total Refunds:  ₹{refunds:,.2f}")
print(f"Net Spending:   ₹{net_spending:,.2f}")
print(f"Net Savings:    ₹{net_savings:,.2f}")

# Monthly financial summary
df["MONTH"] = (
    df["TRANSACTION_DATE"]
    .dt.to_period("M")
    .astype(str)
)

monthly = df.pivot_table(
    index="MONTH",
    columns="TRANSACTION_TYPE",
    values="AMOUNT",
    aggfunc="sum",
    fill_value=0
)

for col in ["Income", "Expense", "Refund"]:
    if col not in monthly.columns:
        monthly[col] = 0

monthly["NET_SPENDING"] = (
    monthly["Expense"] - monthly["Refund"]
)

monthly["NET_SAVINGS"] = (
    monthly["Income"] - monthly["NET_SPENDING"]
)

monthly = monthly.reset_index()

# Category-wise expense summary
category_summary = (
    df[df["TRANSACTION_TYPE"] == "Expense"]
    .groupby("CATEGORY")["AMOUNT"]
    .sum()
    .reset_index()
    .rename(columns={"AMOUNT": "TOTAL_EXPENSE"})
    .sort_values("TOTAL_EXPENSE", ascending=False)
)

# Save outputs
OUTPUTS.mkdir(parents=True, exist_ok=True)

monthly.to_csv(
    OUTPUTS / "monthly_financial_summary.csv",
    index=False
)

category_summary.to_csv(
    OUTPUTS / "category_expense_summary.csv",
    index=False
)

print("\nMonthly summary saved.")
print("Category summary saved.")

print("\n===== MONTHLY FINANCIAL SUMMARY =====")
print(monthly.to_string(index=False))

print("\n===== CATEGORY EXPENSE SUMMARY =====")
print(category_summary.to_string(index=False))
