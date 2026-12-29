# Retail Sales & Profit Dashboard | Power BI

**[Open live Streamlit demo](https://abhi-sales-dashboard.streamlit.app/)** · Explore an interactive sales dashboard on fictional transactions.

An interactive, single-page reporting portfolio project using a Superstore-labelled sales model to review revenue, profit, order-date activity and product performance.

**Stack:** Power BI Desktop · Business intelligence · Data visualisation · DAX measure references

[Open the Power BI report](project1_powerbi.pbix) · [Reproducible report audit](REPORT_AUDIT.md)

**[Local CSV KPI pipeline and benchmark](LOCAL_DATA_GUIDE.md)** · Validate authorized local retail records and create cents-accurate aggregate reports without uploading source data.

## Interactive Streamlit learning demo

A separate Streamlit companion demonstrates sales, profit, margin, filtered category summaries and chronological date charts on **720 fictional generated transactions**. It is not the original Superstore-labelled report or its measured values. No records from the PBIX are used.

Local setup (Python 3.12, as tested):

```bash
python -m pip install -r requirements.txt
streamlit run streamlit_app.py
```

For a free Streamlit Community Cloud deployment, select this repository, branch `main`, entry point `streamlit_app.py`, and Python 3.12. No secrets or paid services are required.

Test the interactive demo locally (including its filter or booking workflow):

```bash
python -m unittest discover -s tests -v
```

## Business objective

Provide a retail analyst with a compact overview of sales scale, total profit and quantity, plus the category and sub-category breakdowns needed to identify where to investigate profitability.

## Dashboard preview

![Sales and profit dashboard with three KPI cards, sales by category and date, and profit by sub-category](https://github.com/user-attachments/assets/5130f230-2f1d-4d02-898a-9625998156c8)

The original saved screenshot shows **2.30M total sales**, **286.40K profit** and **38K quantity**. These are rounded display values in the captured report state, not newly calculated measurements. The source dataset and its currency are not included separately in this repository.

## What the report contains

The committed report definition has one page and seven visual objects: three KPI cards, three charts and a heading.

| Visual | Questions it helps answer |
| --- | --- |
| Total Sales, Profit and Quantity cards | What is the current aggregate reporting scale? |
| Sales by Category | Which product categories account for more sales? |
| Total Sales by Order Date | How are reported sales values distributed across dates? |
| Profit by Sub-Category | Which sub-categories show stronger or weaker profit? |

### Example business questions

- The screenshot shows Technology above Furniture and Office Supplies in sales. Would the order change if comparing profit margin rather than total sales?
- Tables and Bookcases display negative aggregate profit. Investigate discounting, cost structure and returns before making changes.
- The saved date chart is sorted by total sales rather than strictly ascending order date. It must be sorted chronologically before drawing conclusions about seasonality or a time trend.

## Approach

- Use the saved Superstore model's sales, profit, quantity, category, sub-category and order-date fields.
- Present aggregates via cards and charts; the report definition references a measure named `Total Sales`.
- Inspect chart bindings and sorting in the PBIX metadata to understand what is plotted.

The actual DAX formula, source provenance, transformation steps and independent data-quality checks are not available in the static metadata audit. The current definition includes no dedicated slicer visuals; report-level filtering and visual cross-selection behaviour should be tested in Power BI Desktop.

## How to review

1. Download [`project1_powerbi.pbix`](project1_powerbi.pbix) and open it in Power BI Desktop.
2. Review the KPI cards and underlying measure definitions; verify the filter context.
3. Re-sort the Order Date chart ascending before using it for trend analysis. Validate profit totals and source data before making business decisions.
4. If refresh is required, supply the original source and update the local data-source path.
5. Optional: generate a read-only layout inventory without Power BI or access to embedded data rows:

   ```bash
   python tools/inspect_report.py project1_powerbi.pbix
   ```

## Files and validation

| File | Purpose |
| --- | --- |
| [`project1_powerbi.pbix`](project1_powerbi.pbix) | Original interactive report; unchanged |
| [`REPORT_AUDIT.md`](REPORT_AUDIT.md) | Generated page, visual and projected-field inventory |
| [`tools/inspect_report.py`](tools/inspect_report.py) | Standard-library Python report-layout inspector |

The audit reads report metadata and was validated against the committed PBIX. It does not evaluate DAX, refresh the source, or inspect individual records. Live Power BI Desktop validation was unavailable.

**Next improvements:** sort dates chronologically, add date/category slicers, validate the existing sales measure, and add a safely calculated profit-margin measure after confirming the intended numerator and denominator.
