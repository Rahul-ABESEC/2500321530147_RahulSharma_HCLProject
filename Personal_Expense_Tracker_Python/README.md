# Personal Expense Tracker — Python files

Put the SAME original transaction CSV used for Oracle in `data/raw/transactions.csv`.
Expected columns: TRANSACTION_ID, TRANSACTION_DATE, DESCRIPTION, AMOUNT, TRANSACTION_TYPE, CATEGORY, PAYMENT_METHOD. MERCHANT is optional.

Install: `pip install -r requirements.txt`

Run from the project root:
1. `python src/01_explore.py`
2. `python src/02_clean.py`
3. `python src/03_categorize.py`
4. `python src/04_financial_analysis.py`
5. `python src/05_data_quality_report.py`
6. `python src/06_visualize.py`

The raw file is never overwritten. Review flagged rows and inferred categories before loading processed data into Oracle. Keep refund sign conventions consistent with Oracle and Power BI.
