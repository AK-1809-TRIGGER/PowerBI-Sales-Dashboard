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
st.title("Retail Sales & Profit")
st.caption("Interactive Streamlit companion to the Power BI portfolio report • Generated fictional transactions")
st.warning("Synthetic data only. This is an independent illustration, not the original Superstore-labelled dataset or its report values. All orders, prices and costs are fictional; amounts use demo units.")

df = make_demo_data()
st.sidebar.header("Explore the sample")
options = sorted(df["Category"].unique().tolist())
categories = st.sidebar.multiselect("Product category", options, default=options)
month_options = [f"2025-{month:02}" for month in range(1, 13)]
months = st.sidebar.multiselect("Order month", month_options, default=month_options)
df["Month"] = df["Order date"].dt.strftime("%Y-%m")
filtered = df[df["Category"].isin(categories) & df["Month"].isin(months)].copy()

st.caption(f"Showing {len(filtered):,} of {len(df):,} generated transactions.")
if filtered.empty:
    st.info("No matching fictional transactions. Adjust the filters to continue.")
    st.stop()

kpis = metrics(filtered)
a, b, c, d = st.columns(4)
a.metric("Sales (demo units)", f"{kpis['sales']:,.0f}")
b.metric("Profit (demo units)", f"{kpis['profit']:,.2f}")
c.metric("Quantity", f"{kpis['quantity']:,}")
d.metric("Profit margin", f"{kpis['margin']:.2f}%")
st.caption("Profit = sales minus generated cost. Profit margin = aggregate profit ÷ aggregate sales.")
a, b = st.columns(2)
a.subheader("Sales by category")
a.bar_chart(filtered.groupby("Category")["Sales"].sum().sort_values(ascending=False))
b.subheader("Profit by subcategory")
b.bar_chart(filtered.groupby("Subcategory")["Profit"].sum().sort_values())
st.subheader("Monthly sales trend")
trend = filtered.groupby("Month")["Sales"].sum().reindex(sorted(months), fill_value=0)
trend.index = pd.to_datetime(trend.index, format="%Y-%m")
st.line_chart(trend, x_label="Month", y_label="Sales (demo units)")
st.caption("Months appear in chronological order. A selected month with no matching rows is shown as zero.")
st.subheader("Category performance")
detail = filtered.groupby("Category")[["Sales", "Profit", "Quantity"]].sum()
detail["Profit margin (%)"] = (100 * detail["Profit"] / detail["Sales"]).round(2)
st.dataframe(detail.round(2), width="stretch")
st.download_button("Download category summary (CSV)", detail.round(2).to_csv().encode("utf-8"),
                   file_name="synthetic_category_summary.csv", mime="text/csv")

with st.expander("About this companion"):
    st.write("The original Power BI report displays sales, profit and quantity KPIs, sales by category and order date, and profit by subcategory. Its original source dataset and currency are not separately available. This page uses a fresh, deterministic fictional sample to demonstrate the same reporting patterns.")
    st.markdown("[Review the original PBIX and metadata audit](https://github.com/AK-1809-TRIGGER/PowerBI-Sales-Dashboard)")
    st.write("No original PBIX records are extracted or displayed; no user uploads, credentials or external services are required.")
    st.write("For authorized local retail CSVs, the repository provides a separate validated KPI command-line tool; no data is uploaded to this demo.")
