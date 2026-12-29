# Local retail KPI pipeline

The original PBIX lacks a separately available validated data source. The public Streamlit companion remains a safe fictional sample; it is not a claim of real retail-company outcomes. Its category summary can now be downloaded as CSV and monthly trend uses date values.

For authorized business records on **your own local computer**, the standalone standard-library Python tool validates one record per unique order, rejects ambiguous/malformed rows rather than silently dropping them, and writes only aggregate JSON. No network service or API key is involved.

```bash
python sales_kpi.py examples/sample_orders.csv
python sales_kpi.py authorized_orders.csv > summary.json
```

Required UTF-8 CSV columns (any order): `order_id,order_date,category,subcategory,quantity,sales,cost`. IDs must be unique after whitespace trimming; valid dates use YYYY-MM-DD; quantity is a nonnegative integer; sales and cost are nonnegative amounts with up to two decimal places in a single, consistent currency. A refund/credit-note model, currency conversion and line-item grain would need explicit additional rules. Up to one million rows are allowed by this local tool; actual memory depends on distinct IDs and group labels.

Totals, category, month and category/subcategory breakdowns use integer cents; profit is sales minus costs. Weighted profit margin is profit divided by total sales, with JSON null for zero sales. An invalid input exits with status 2 and no JSON payload. No order IDs or raw rows appear in the report, but group names may themselves be sensitive; keep authorized local data and reports private.

## Local benchmark and tests

```bash
python -m benchmarks.benchmark_local
python -m unittest discover -s tests -v
```

Three fresh local Python 3.12 processes analyzed 100,000 generated rows (6,214,562 bytes) and matched an independently accumulated integer-cents oracle. Median processing time 1.218 s; median process peak RSS 21,280 KiB (Linux). All runs returned quantity 550,000, sales cents 605,550,000, cost cents 442,001,000, profit cents 163,549,000 and 27.01% weighted margin. File generation is excluded from analysis timing. These are local synthetic stress results, not live hosting latency or real client data.

The interactive synthetic demo also passed every 32,768 category/month subset combination in a separate independent calculation audit. The original Power BI report remains a distinct artifact: DAX, source refresh, data rights and desktop interaction require verification before use with real data.
