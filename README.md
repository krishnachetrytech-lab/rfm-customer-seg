# Customer Segmentation and Retention Analysis (RFM)

![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-3776AB?logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQL-SQLite-003B57?logo=sqlite&logoColor=white)
![Tableau](https://img.shields.io/badge/BI-Tableau-E97627?logo=tableau&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

End-to-end customer value and retention analysis built on the **UCI Online Retail** transactional dataset to prioritize win-back spend, protect high-value cohorts, and separate active buyers from lapsed accounts.

| Attribute | Details |
| :--- | :--- |
| **Author** | Krishna Chetry |
| **Role Focus** | Data Analyst / Analytics Engineering Intern |
| **Tech Stack** | Python (`pandas`, `openpyxl`, `sqlite3`), SQL (SQLite aggregations), Tableau |
| **Companion Projects** | [Multi-Channel Conversion & Funnel Leak Audit](https://github.com/krishnachetrytech-lab/Funnel_audit) · [Cohort Retention & Subscription Churn Audit](https://github.com/krishnachetrytech-lab/subscription-churn-audit) |

---

## Business Question

Where should a retail retention team focus its win-back and loyalty budget so it protects core revenue without over-spending on unrecoverable or low-value accounts?

---

## Data Source

- **Dataset:** UCI Machine Learning Repository — **Online Retail** (`Online Retail.xlsx`), UK-based online shop order line items.
- **RFM Reference Date:** `MAX(InvoiceDate) + 1 day` across the cleaned transaction log.
- **Currency Note:** Revenue and monetary figures reflect raw dataset units (no FX conversion applied).

---

## Data Cleaning & Row-Count Funnel

Executed in `01_clean_retail.py` in strict order to prevent unidentifiable buyers, cancelled invoices, and duplicate lines from skewing customer scoring:

| Step | Action | Rows Remaining | Rows Removed |
| :--- | :--- | :---: | :---: |
| **0. Raw Load** | Loaded `data/Online Retail.xlsx` | 541,909 | — |
| **1. Null IDs** | Dropped rows missing `CustomerID` | 406,829 | 135,080 |
| **2. Cancellations** | Excluded invoices starting with `C` | 397,924 | 8,905 |
| **3. Invalid Values** | Filtered `Quantity > 0` and `UnitPrice > 0` | 397,884 | 40 |
| **4. Deduplication** | Removed exact duplicate rows & added `Revenue` | 392,692 | 5,192 |

**Net reduction:** **149,217 rows removed** (`541,909 → 392,692`).

---

## Key Findings (4,338 Customers)

Computed in `02_rfm_analysis.py` after loading `retail_clean.csv` into SQLite (`rfm.db`), calculating **Recency** (days since last order), **Frequency** (distinct `InvoiceNo`), and **Monetary** (`SUM(Revenue)`), and scoring **R / F / M** on a 1–5 scale (with lower recency days mapped to higher `R` scores):

| Segment | Customers | Customer Share | Revenue | Revenue Share | Avg. Recency (Days) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Champions** | 948 | 21.85% | 5,752,618.52 | 64.73% | 12.1 |
| **Other** | 1,984 | 45.74% | 1,357,010.60 | 15.27% | 70.7 |
| **Loyal** | 412 | 9.50% | 1,128,936.18 | 12.70% | 80.2 |
| **At Risk** | 170 | 3.92% | 460,228.31 | 5.18% | 161.0 |
| **Lost** | 824 | 18.99% | 188,415.28 | 2.12% | 227.1 |

- **Extreme revenue concentration:** **Champions** represent **21.85%** of customers yet generate **64.73%** of total revenue.
- **High-leverage win-back pool:** **At Risk** customers are only **3.92%** of the base (170 buyers, ~161 days since last order) but hold **460,228.31** (**5.18%**) in historical spend—far out-valuing **Lost** accounts (824 customers, **2.12%** of revenue).

---

## Dashboard

![RFM Customer Segmentation & At-Risk Win-Back Dashboard](outputs/rfm_dashboard.png)

---

## Primary Recommendation

Launch a **tiered, time-boxed win-back campaign targeting the top At Risk accounts first** (e.g., high-spend buyers inactive ~120–180 days with personalized bundles or early-access restocks), while keeping **Champions** on non-discounted loyalty/VIP perks to avoid margin erosion.

---

## Project Structure

```text
rfm-customer-segmentation/
├── data/
│   ├── Online Retail.xlsx        # Raw UCI dataset (ignored if not committed)
│   └── retail_clean.csv          # Cleaned 392,692-row output from Stage 1
├── outputs/
│   ├── rfm_segments.csv          # Customer-level RFM scores & segment labels
│   ├── rfm_summary.csv           # Segment customer/revenue shares
│   └── rfm_dashboard.png         # 1-page Tableau dashboard export
├── 01_clean_retail.py            # Cleaning audit & CSV export
├── 02_rfm_analysis.py            # SQLite load, RFM scoring & segment summary
└── README.md
