# Retail Sales & Profit Dashboard

**Retail intelligence • Power BI • pandas • Streamlit**

A retail reporting portfolio project that turns transactions into an interactive KPI overview, product breakdowns and monthly trends. The browser demo is a safe, reproducible synthetic-data companion to the separately preserved Power BI report.

**[Open the live dashboard →](https://abhi-sales-dashboard.streamlit.app/)** · [Power BI report](project1_powerbi.pbix) · [Validation and benchmark](LOCAL_DATA_GUIDE.md) · [Report metadata audit](REPORT_AUDIT.md)

> The live sample contains **720 generated fictional transactions across three product categories and twelve months**. It does not use the original report data or represent an actual retailer.

## Real-world problem → solution

| **Problem** | **Solution demonstrated in this portfolio** |
| --- | --- |
| Manual sales summaries often conceal low-margin products; high revenue can still produce weak profit. | Compare sales, profit, quantity and **weighted profit margin** by product category and subcategory. |
| The original PBIX saved date chart is sorted by sales rather than date; no dedicated slicers are present. | The separate Streamlit companion uses chronological monthly trends (including zero-matching selected months) and interactive category/month filters. |
| Preparing a consistent filtered summary for business reviews can be repetitive, and malformed source rows can undermine totals. | Export the current category summary as CSV. The separate local-only CSV KPI pipeline validates input and computes aggregate results using integer cents. |

**Business use case:** A retail analyst can flag low-margin categories for pricing, discount or cost investigation, compare monthly performance and share the filtered category summary with managers.

**Verified example — full fictional sample:** Technology has the highest sales (114,890 demo units), but its weighted margin is 13.70%, below Office Supplies at 15.48% (102,723 sales). This illustrates why sales alone is an incomplete profitability signal; it is not a real retailer outcome.

**Inspect the artifacts:** [Power BI PBIX file](project1_powerbi.pbix) · [Metadata audit](REPORT_AUDIT.md) · [Streamlit source](streamlit_app.py) · [Local KPI validation tool](sales_kpi.py)

The original PBIX is unchanged. The synthetic companion addresses the reporting patterns separately, not by repairing or refreshing the original report. This is a learning build with AI-assisted maintenance; no real company deployment or savings are claimed.

## What the dashboard demonstrates

| Capability | What a reviewer can explore |
| --- | --- |
| KPI cards | Aggregate sales, profit, quantity and weighted profit margin |
| Interactive filters | Category and month selections with immediate recalculation and an explicit empty state |
| Product performance | Sales by category and profit by subcategory |
| Historical trend | Monthly sales on a chronological axis, including selected months with zero matching rows |
| Data export | Download the currently filtered category-level CSV summary |

The dashboard's fixed-seed input makes the same selection reproducible across sessions. Profit equals sales minus cost; weighted profit margin is aggregate profit divided by aggregate sales, not an average of row margins.

## Verified results

| Evidence | Recorded result |
| --- | --- |
| Automated test suite | **26 tests passed** — UI/filter regression and local CSV validation |
| Independent calculation audit | **32,768 category/month subset combinations passed** (8 possible category subsets × 4,096 month subsets, including empty selections) |
| Local stress fixture | **100,000 generated rows**, 6,214,562-byte CSV |
| Local processing time | **1.218 s** median, three fresh Python 3.12 processes |
| Peak process memory | **21,280 KiB** median peak RSS on Linux |
| Calculation integrity | Exact independent integer-cents oracle agreement on all three local runs |

The local stress test exercises the separate `sales_kpi.py` command-line pipeline, not the public dashboard. File generation is excluded from timing. These are measured local synthetic results, not hosted-app response times, customer savings, or a guarantee for other hardware and datasets.

**[Read methodology, expected totals and reproducibility details](LOCAL_DATA_GUIDE.md)**.

## Architecture

```text
Streamlit browser demo                 Local-only CSV validation tool
fixed-seed synthetic transactions      authorized UTF-8 CSV
       │                                      │
       ▼                                      ▼
pandas filter + aggregate              schema, type and unique-ID checks
       │                                      │
       ▼                                      ▼
KPI cards / charts / CSV               integer-cents aggregate JSON
```

The two entry points are independent. The public demo intentionally has no upload control, credentials, or external API calls. The local tool supports an explicit input contract, rejects invalid records instead of silently dropping them, and emits only aggregate output. It is not a hosting service.

## Quickstart

Python 3.12, as tested:

```bash
python -m pip install -r requirements.txt
streamlit run streamlit_app.py
```

Run the local CSV example, reproduce the synthetic stress benchmark and execute regression tests:

```bash
python sales_kpi.py examples/sample_orders.csv
python -m benchmarks.benchmark_local
python -m unittest discover -s tests -v
```

For Streamlit Community Cloud, use branch `main`, entry point `streamlit_app.py`, Python 3.12 and the committed theme configuration. No secrets or paid services are required.

## Original Power BI report

The separately committed single-page Superstore-labelled PBIX contains seven visual objects: three KPI cards, three charts and a heading. The report metadata references a measure named `Total Sales`. It is unchanged and not the source for the browser demo.

![Original Power BI report showing sales, profit and quantity KPI cards, sales by category and date, and profit by subcategory](https://github.com/user-attachments/assets/5130f230-2f1d-4d02-898a-9625998156c8)

The saved screenshot displays **2.30M sales**, **286.40K profit** and **38K quantity**. These are rounded values in the captured report state, not independently recomputed metrics. Its source dataset and currency are not supplied separately.

### Business questions

- Do the categories with high sales also have strong profit margins?
- Which product groups need further cost, discounts or returns investigation? The original screenshot shows negative aggregate profit for Tables and Bookcases.
- Does sorting the original date chart chronologically change the interpretation of sales activity? The saved chart is sorted by total sales, so it needs correction before using it for trend analysis.

### How to review the PBIX

1. Download [the original report](project1_powerbi.pbix) and open it in Power BI Desktop.
2. Verify DAX measures and filter context; re-sort the Order Date chart by date ascending.
3. Validate underlying data and supply the authorized original source if refresh is needed. Report filtering and visual cross-selection require Desktop validation; the original report has no dedicated slicers.
4. Optional: inspect report layout metadata without opening or extracting source data:

```bash
python tools/inspect_report.py project1_powerbi.pbix
```

## Project files

| File | Purpose |
| --- | --- |
| [`streamlit_app.py`](streamlit_app.py) | Deterministic interactive dashboard |
| [`.streamlit/config.toml`](.streamlit/config.toml) | Native dashboard theme |
| [`sales_kpi.py`](sales_kpi.py) | Validated, local-only CSV KPI tool |
| [`benchmarks/benchmark_local.py`](benchmarks/benchmark_local.py) | Synthetic load fixture and independent aggregate oracle |
| [`tests/`](tests/) | Automated regression tests |
| [`LOCAL_DATA_GUIDE.md`](LOCAL_DATA_GUIDE.md) | CSV contract, benchmark environment and reproduction |
| [`project1_powerbi.pbix`](project1_powerbi.pbix) | Original saved report, unchanged |
| [`REPORT_AUDIT.md`](REPORT_AUDIT.md) · [`tools/inspect_report.py`](tools/inspect_report.py) | Read-only report metadata audit and its extractor |

## Limitations

This is a learning portfolio build with AI-assisted maintenance, not a verified production analytics system. Source provenance and rights, actual DAX formulas, Power BI Desktop interactions, transformation logic and refresh behavior are not established by the static metadata audit. Do not treat the public fictional sample or local stress data as actual business records. Real deployment requires a validated source, agreed transaction grain and currency, and relevant access controls.

The next desktop improvements would be chronological date sorting, dedicated category/date slicers, verified formulas and a correctly weighted margin measure after identifying and validating the original source.
