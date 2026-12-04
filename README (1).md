# Duka Sales Exploration & Mobile Money Agent Clean-Up

**Analyst:** Owen Juniour  
**Cohort:** PLP Data Analytics — Week 3  
**Repository:** `plp-da-a3-duka-sales-and-agent-cleanup`

## Project Overview

This repository completes two client engagements using `pandas` and `numpy`:
1. **Engagement 1 · Duka Electronics:** Half-year (January–June 2026) exploratory sales analysis across five Kenyan branches (1,000 orders), complete with derived features, management insights, `outputs/premium_online_coast_capital.csv`, and an Excel summary workbook (`excel/duka_branch_summary.xlsx`).
2. **Engagement 2 · Mobile Money Agent Network:** Six-dimension data quality audit, reusable `clean_agent_data()` pipeline in `cleaning_pipeline.py`, post-merge validation against `agents.csv`, county/weekly summaries, and clean export to `outputs/agent_transactions_clean.csv`.

## How to Regenerate Data & Run Each Notebook

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Regenerate raw datasets (`duka_sales.csv`, `agents.csv`, `agent_transactions.csv`):
   ```bash
   python generate_data.py
   ```
   *(Raw generated CSVs are excluded from Git tracking; only `outputs/` and `excel/` deliverables are committed.)*
3. Open and run both notebooks from top to bottom (**Restart & Run All**):
   - `duka_sales_exploration.ipynb` — [Open in Colab](https://colab.research.google.com/github/owenjuniour-max/plp-da-a3-duka-sales-and-agent-cleanup/blob/main/duka_sales_exploration.ipynb)
   - `agent_cleanup.ipynb` — [Open in Colab](https://colab.research.google.com/github/owenjuniour-max/plp-da-a3-duka-sales-and-agent-cleanup/blob/main/agent_cleanup.ipynb)

## Duka Electronics · Executive Summary

- **Branch Concentration:** Nairobi leads all five branches by generating **36.4%** of total revenue, nearly double second-placed Mombasa (**19.5%**), followed by Nakuru (**16.7%**), Kisumu (**15.1%**), and Eldoret (**12.3%**).
- **Top Product Driver:** Laptops alone generate **KES 41,535,000** in revenue—more than twice second-placed Tablets (**KES 19,348,000**)—while lower-priced items drive unit volume.
- **Channel Parity:** Online orders (**320** orders) average **KES 71,207** per order, virtually matching In-store (**579** orders at **KES 70,759**), while Phone orders (**101** orders) average **KES 79,576**.
- **Weekly & Monthly Seasonality:** Weekdays generated **KES 51,856,200** across **723** orders (avg **KES 71,724**/order), while weekends generated **KES 19,936,300** across **277** orders (avg **KES 71,972**/order); **April** led all months at **KES 13,518,300**, beating **June** (**KES 10,903,400**) by **24.0%**.
- **Premium Coast & Capital Online Segment:** Premium Online orders in Nairobi and Mombasa accounted for **83** orders worth **KES 10,218,000**, exported to `outputs/premium_online_coast_capital.csv`.

## Agent Network · Row Count Summary

- **Raw `agent_transactions.csv` rows:** **612** (600 base records + 12 injected duplicates)
- **Clean `outputs/agent_transactions_clean.csv` rows:** **600** (12 duplicate `txn_id` rows removed; 20 missing/invalid amounts imputed & flagged; 7 unregistered `AG099` transactions preserved and tagged `county = "Unknown"`)
