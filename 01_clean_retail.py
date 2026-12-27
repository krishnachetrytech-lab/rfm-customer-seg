import pandas as pd

raw_path = "data/Online Retail.xlsx"
df = pd.read_excel(raw_path)

print(df.head())
print(df.info())
print(df.describe(include="all"))

start_rows = len(df)
print(f"Start rows: {start_rows:,}")

# 1. Drop rows with missing CustomerID
df = df.dropna(subset=["CustomerID"]).copy()
df["CustomerID"] = df["CustomerID"].astype(int).astype(str)
print(f"After dropping null CustomerID: {len(df):,}")

# 2. Remove cancelled orders (InvoiceNo starting with 'C')
df["InvoiceNo"] = df["InvoiceNo"].astype(str)
df = df[~df["InvoiceNo"].str.startswith("C")].copy()
print(f"After removing cancellations (C*): {len(df):,}")

# 3. Remove zero/negative Quantity or UnitPrice
df = df[(df["Quantity"] > 0) & (df["UnitPrice"] > 0)].copy()
print(f"After positive Quantity & UnitPrice: {len(df):,}")

# 4. Drop exact duplicate rows
df = df.drop_duplicates().copy()
print(f"After deduplication: {len(df):,}")

# 5. Add Revenue
df["Revenue"] = df["Quantity"] * df["UnitPrice"]
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

print(f"End rows: {len(df):,} (removed {start_rows - len(df):,})")
df.to_csv("data/retail_clean.csv", index=False)
