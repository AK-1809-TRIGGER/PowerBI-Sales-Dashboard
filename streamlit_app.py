"""Synthetic companion to the original PBIX retail sales dashboard."""
import random

import pandas as pd
import streamlit as st


@st.cache_data
def make_demo_data():
    """Generate fictional transactions from a fixed seed, not original records."""
    rng = random.Random(2026)
    categories = {
        "Technology": ("Accessories", "Devices", "Supplies"),
        "Office Supplies": ("Binders", "Paper", "Storage"),
        "Furniture": ("Chairs", "Desks", "Shelving"),
    }
    start = pd.Timestamp("2025-01-01")
    records = []
    for i in range(720):
        category = rng.choice(list(categories))
        quantity = rng.randint(1, 10)
        unit_price = rng.randint(10, 150)
        sales = quantity * unit_price
        # Independent generated cost; some fictional orders run at a loss.
        cost = round(sales * rng.uniform(0.45, 1.25), 2)
        records.append({
            "Demo order": f"Demo-{i+1:04}",
            "Order date": start + pd.Timedelta(days=rng.randrange(365)),
            "Category": category,
            "Subcategory": rng.choice(categories[category]),
            "Quantity": quantity,
            "Sales": sales,
            "Cost": cost,
            "Profit": round(sales - cost, 2),
        })
    return pd.DataFrame(records)


def metrics(frame):
    sales = frame["Sales"].sum()
    profit = frame["Profit"].sum()
    return {
        "sales": sales,
        "profit": profit,
        "quantity": int(frame["Quantity"].sum()),
        "margin": 100 * profit / sales if sales else 0.0,
    }


st.set_page_config(page_title="Retail Sales & Profit · Demo", page_icon="📈", layout="wide")
REPO = "https://github.com/AK-1809-TRIGGER/PowerBI-Sales-Dashboard"

with st.container(border=True):
    st.caption("BUSINESS INTELLIGENCE  /  PORTFOLIO DEMO")
    st.title("Retail Sales & Profit")
    st.markdown("Explore category performance, profitability and monthly sales trends in an interactive reporting workspace.")
    st.caption("Power BI companion • Python • pandas • Streamlit")
    st.markdown(f"[Source repository]({REPO}) · [Benchmark methodology]({REPO}/blob/main/LOCAL_DATA_GUIDE.md)")

st.warning("Synthetic data only. This is an independent illustration, not the original Superstore-labelled dataset or its report values. All orders, prices and costs are fictional; amounts use demo units.")

with st.container(border=True):
    st.subheader("Real-world problem & solution")
    problem, solution = st.columns(2, gap="medium")
    with problem:
        st.markdown("**Problem · Sales is not profit**")
        st.markdown("Manual summaries can hide low-margin products and mix up month order. The original Power BI report has no dedicated slicers and its saved date chart is sorted by sales, not by date.")
    with solution:
        st.markdown("**Solution · Make reporting decision-ready**")
        st.markdown("The separate companion adds category and month filters, sales vs. profit and weighted margin, chronological trends, and exportable summaries. A local-only CSV tool separately validates input and computes exact cents-based aggregates.")
    st.markdown("**Business use:** Identify low-margin categories for pricing or cost review, monitor monthly performance, and share a filtered report with managers.")
    st.success("Verified example (full fictional sample, not current filters): Technology has the highest sales (114,890 demo units), but its margin is 13.70%, below Office Supplies at 15.48%. High sales alone can miss a profitability problem.")
    st.markdown(f"**Explore the actual artifacts:** [Power BI PBIX]({REPO}/blob/main/project1_powerbi.pbix) · [Report metadata audit]({REPO}/blob/main/REPORT_AUDIT.md) · [Streamlit source]({REPO}/blob/main/streamlit_app.py) · [Local CSV KPI tool]({REPO}/blob/main/sales_kpi.py)")
    st.caption("The browser companion corrects those reporting patterns on fictional data; the original PBIX is preserved unchanged. Its source, DAX and refresh behavior have not been verified.")

with st.container(border=True):
    st.subheader("Validation & performance")
    st.caption("Reproducible engineering evidence — distinct from the interactive sample")
    p1, p2, p3 = st.columns(3, gap="medium")
    with p1:
        st.markdown("### 100,000")
        st.caption("Generated CSV rows · separate local pipeline")
    with p2:
        st.markdown("### 1.218 s")
        st.caption("Median local processing · 3 fresh runs")
    with p3:
        st.markdown("### 21,280 KiB")
        st.caption("Median local process peak RSS · Linux")
    st.markdown("**26 automated tests passed** · **32,768 filter combinations verified** in a separate calculation audit.")
    st.caption("The local synthetic benchmark matched an independent integer-cents oracle. Timing excludes file generation; it is not public Streamlit latency or a real client result.")
    st.markdown(f"[Full methodology, expected totals and reproduction command]({REPO}/blob/main/LOCAL_DATA_GUIDE.md)")

df = make_demo_data()
st.sidebar.header("Explore the sample")
st.sidebar.caption("Filter the fictional dataset by category and month. All KPIs and charts respond to the selection.")
options = sorted(df["Category"].unique().tolist())
categories = st.sidebar.multiselect("Product category", options, default=options)
month_options = [f"2025-{month:02}" for month in range(1, 13)]
months = st.sidebar.multiselect("Order month", month_options, default=month_options)
df["Month"] = df["Order date"].dt.strftime("%Y-%m")
filtered = df[df["Category"].isin(categories) & df["Month"].isin(months)].copy()

st.sidebar.divider()
st.sidebar.caption("DATA & PRIVACY")
st.sidebar.write("Fixed-seed 2025 sample · 720 fictional transactions. No data uploads or credentials.")
st.sidebar.markdown(f"[View project files]({REPO})")
st.header("Performance overview")
st.caption(f"Showing {len(filtered):,} of {len(df):,} generated transactions.")
if filtered.empty:
    st.info("No matching fictional transactions. Adjust the filters to continue.")
    st.stop()

kpis = metrics(filtered)
a, b, c, d = st.columns(4)
a.metric("Sales (demo units)", f"{kpis['sales']:,.0f}", border=True)
b.metric("Profit (demo units)", f"{kpis['profit']:,.2f}", border=True)
c.metric("Quantity", f"{kpis['quantity']:,}", border=True)
d.metric("Profit margin", f"{kpis['margin']:.2f}%", border=True)
st.caption("Profit = sales minus generated cost. Profit margin = aggregate profit ÷ aggregate sales.")
st.header("Portfolio analytics")
a, b = st.columns(2, gap="medium")
with a.container(border=True):
    st.subheader("Sales by category")
    st.caption("Compare aggregate sales across product categories.")
    st.bar_chart(filtered.groupby("Category")["Sales"].sum().sort_values(ascending=False),
                 color="#087F77")
with b.container(border=True):
    st.subheader("Profit by subcategory")
    st.caption("Identify products contributing to aggregate profit or loss.")
    st.bar_chart(filtered.groupby("Subcategory")["Profit"].sum().sort_values(),
                 color="#365E83")
with st.container(border=True):
    st.subheader("Monthly sales trend")
    trend = filtered.groupby("Month")["Sales"].sum().reindex(sorted(months), fill_value=0)
    trend.index = pd.to_datetime(trend.index, format="%Y-%m")
    st.line_chart(trend, x_label="Month", y_label="Sales (demo units)", color="#087F77")
    st.caption("Months appear in chronological order. A selected month with no matching rows is shown as zero.")
with st.container(border=True):
    st.subheader("Category performance")
    st.caption("Inspect the aggregated KPIs and export the current selection.")
    detail = filtered.groupby("Category")[["Sales", "Profit", "Quantity"]].sum()
    detail["Profit margin (%)"] = (100 * detail["Profit"] / detail["Sales"]).round(2)
    st.dataframe(detail.round(2), width="stretch")
    st.download_button("Download category summary (CSV)", detail.round(2).to_csv().encode("utf-8"),
                       file_name="synthetic_category_summary.csv", mime="text/csv",
                       type="primary")

with st.expander("About this companion"):
    st.write("The original Power BI report displays sales, profit and quantity KPIs, sales by category and order date, and profit by subcategory. Its original source dataset and currency are not separately available. This page uses a fresh, deterministic fictional sample to demonstrate the same reporting patterns.")
    st.markdown("[Review the original PBIX and metadata audit](https://github.com/AK-1809-TRIGGER/PowerBI-Sales-Dashboard)")
    st.write("No original PBIX records are extracted or displayed; no user uploads, credentials or external services are required.")
    st.write("For authorized local retail CSVs, the repository provides a separate validated KPI command-line tool; no data is uploaded to this demo.")
