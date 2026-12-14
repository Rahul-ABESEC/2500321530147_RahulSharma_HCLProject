from common import load_data, OUTPUTS

df = load_data()
print("\nFIRST ROWS\n", df.head())
print("\nSHAPE:", df.shape)
print("\nDATA TYPES\n", df.dtypes)
print("\nSUMMARY\n", df.describe(include="all"))
print("\nMISSING VALUES\n", df.isna().sum())
print("\nDUPLICATE ROWS:", df.duplicated().sum())
print("\nTRANSACTION TYPES\n", df["TRANSACTION_TYPE"].value_counts(dropna=False))
print("\nCATEGORIES\n", df["CATEGORY"].value_counts(dropna=False))
df.isna().sum().rename("missing_count").to_csv(OUTPUTS / "initial_missing_profile.csv")
