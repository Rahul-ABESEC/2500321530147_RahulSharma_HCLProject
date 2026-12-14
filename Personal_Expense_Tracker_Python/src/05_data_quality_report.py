import pandas as pd
from common import PROCESSED, OUTPUTS

path = PROCESSED / "transactions_categorized_review.csv"
if not path.exists():
    raise FileNotFoundError("Run 03_categorize.py first.")
df = pd.read_csv(path, parse_dates=["TRANSACTION_DATE"])
amount = pd.to_numeric(df["AMOUNT"], errors="coerce")
checks = [
    ("Missing transaction ID", df["TRANSACTION_ID"].isna().sum(), "Investigate missing IDs."),
    ("Duplicate transaction ID", df["TRANSACTION_ID"].duplicated().sum(), "IDs should be unique."),
    ("Invalid date", df["TRANSACTION_DATE"].isna().sum(), "Review unparsed dates."),
    ("Invalid/missing amount", amount.isna().sum(), "Review amount conversion."),
    ("Zero/negative amount", (amount <= 0).sum(), "Confirm source convention."),
    ("Uncategorised", df["CATEGORY"].fillna("").astype(str).str.lower().isin(["", "uncategorised"]).sum(), "Review category assignments."),
    ("Invalid transaction type", (~df["TRANSACTION_TYPE"].isin(["Income", "Expense", "Refund"])).sum(), "Expected Income, Expense, Refund.")
]
report = pd.DataFrame(checks, columns=["CHECK", "ISSUE_COUNT", "NOTES"])
report.to_csv(OUTPUTS / "data_quality_report.csv", index=False)
with pd.ExcelWriter(OUTPUTS / "Data_Quality_Report.xlsx", engine="openpyxl") as writer:
    report.to_excel(writer, sheet_name="Quality Checks", index=False)
    df[df["CATEGORY"].fillna("").astype(str).str.lower().eq("uncategorised")].to_excel(writer, sheet_name="Uncategorised", index=False)
print(report.to_string(index=False))
