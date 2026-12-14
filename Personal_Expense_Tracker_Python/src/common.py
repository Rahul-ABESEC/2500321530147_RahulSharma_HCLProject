from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "transactions.csv"
PROCESSED = ROOT / "data" / "processed"
OUTPUTS = ROOT / "outputs"
PROCESSED.mkdir(parents=True, exist_ok=True)
OUTPUTS.mkdir(parents=True, exist_ok=True)

COLUMN_ALIASES = {
    "ID": "TRANSACTION_ID",
    "TRANSACTION ID": "TRANSACTION_ID",
    "TRANSACTION_ID": "TRANSACTION_ID",

    "DATE": "TRANSACTION_DATE",
    "TRANSACTION DATE": "TRANSACTION_DATE",
    "TRANSACTION_DATE": "TRANSACTION_DATE",

    "DESCRIPTION": "DESCRIPTION",

    "TYPE": "TRANSACTION_TYPE",
    "TRANSACTION TYPE": "TRANSACTION_TYPE",
    "TRANSACTION_TYPE": "TRANSACTION_TYPE",

    "AMOUNT": "AMOUNT",
    "AMOUNT (INR)": "AMOUNT",

    "CATEGORY": "CATEGORY",

    "PAYMENT METHOD": "PAYMENT_METHOD",
    "PAYMENT_METHOD": "PAYMENT_METHOD",

    "MERCHANT": "MERCHANT"
}
REQUIRED = ["TRANSACTION_ID", "TRANSACTION_DATE", "DESCRIPTION", "AMOUNT",
            "TRANSACTION_TYPE", "CATEGORY", "PAYMENT_METHOD"]

def load_data():
    if not RAW.exists():
        raise FileNotFoundError(f"Copy your original CSV to: {RAW}")
    df = pd.read_csv(RAW)
    df.columns = [str(c).strip().upper().replace("_", " ") for c in df.columns]
    df = df.rename(columns=COLUMN_ALIASES)
    df.columns = [c.replace(" ", "_") for c in df.columns]
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns {missing}. Actual columns: {list(df.columns)}. Update ALIASES in common.py.")
    return df
