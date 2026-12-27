import sqlite3
import pandas as pd

df = pd.read_csv("data/retail_clean.csv", parse_dates=["InvoiceDate"])

conn = sqlite3.connect("rfm.db")
df.to_sql("retail_clean", conn, if_exists="replace", index=False)

rfm_sql = """
WITH bounds AS (
    SELECT DATE(MAX(InvoiceDate), '+1 day') AS ref_date
    FROM retail_clean
),
customer_rfm AS (
    SELECT
        r.CustomerID,
        CAST(julianday(b.ref_date) - julianday(MAX(r.InvoiceDate)) AS INT) AS recency_days,
        COUNT(DISTINCT r.InvoiceNo) AS frequency,
        ROUND(SUM(r.Revenue), 2) AS monetary
    FROM retail_clean r
    CROSS JOIN bounds b
    GROUP BY r.CustomerID, b.ref_date
)
SELECT * FROM customer_rfm;
"""
rfm = pd.read_sql(rfm_sql, conn)
conn.close()

# 1-5 quintile scores (R inverted: lower recency_days -> higher score)
rfm["R"] = pd.qcut(rfm["recency_days"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
rfm["F"] = pd.qcut(rfm["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
rfm["M"] = pd.qcut(rfm["monetary"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)

def label_segment(row):
    if row["R"] >= 4 and row["F"] >= 4 and row["M"] >= 4:
        return "Champions"
    if row["F"] >= 4 and row["M"] >= 4:
        return "Loyal"
    if row["M"] >= 4 and row["R"] <= 2:
        return "At Risk"
    if row["R"] <= 2 and row["F"] <= 2 and row["M"] <= 2:
        return "Lost"
    return "Other"

rfm["Segment"] = rfm.apply(label_segment, axis=1)
rfm.to_csv("outputs/rfm_segments.csv", index=False)

total_customers = len(rfm)
total_revenue = rfm["monetary"].sum()

summary = (
    rfm.groupby("Segment", as_index=False)
    .agg(
        customers=("CustomerID", "count"),
        revenue=("monetary", "sum"),
        avg_recency_days=("recency_days", "mean"),
    )
    .assign(
        customer_share_pct=lambda d: (d["customers"] / total_customers * 100).round(2),
        revenue_share_pct=lambda d: (d["revenue"] / total_revenue * 100).round(2),
    )
    .sort_values("revenue", ascending=False)
)
summary.to_csv("outputs/rfm_summary.csv", index=False)
print(summary.to_string(index=False))
