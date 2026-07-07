"""
app.py
------
Inventory Management Dashboard
Built with Streamlit + Plotly + TextBlob

Run with:
    streamlit run app.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from utils.sentiment import analyze_feedback

# ----------------------------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------------------------
st.set_page_config(
    page_title="Inventory Management Dashboard",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = "data/inventory_data.csv"


# ----------------------------------------------------------------------
# DATA LOADING
# ----------------------------------------------------------------------
@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["last_restocked"])
    df["stock_value"] = df["stock_quantity"] * df["unit_price"]
    df["stock_status"] = df.apply(
        lambda r: "Out of Stock" if r["stock_quantity"] == 0
        else ("Low Stock" if r["stock_quantity"] <= r["reorder_level"] else "In Stock"),
        axis=1,
    )
    df = analyze_feedback(df, text_column="supplier_feedback")
    return df


df = load_data(DATA_PATH)

# ----------------------------------------------------------------------
# SIDEBAR FILTERS
# ----------------------------------------------------------------------
st.sidebar.title("📦 Filters")

categories = ["All"] + sorted(df["category"].unique().tolist())
selected_category = st.sidebar.selectbox("Category", categories)

suppliers = ["All"] + sorted(df["supplier"].unique().tolist())
selected_supplier = st.sidebar.selectbox("Supplier", suppliers)

status_options = ["All"] + sorted(df["stock_status"].unique().tolist())
selected_status = st.sidebar.selectbox("Stock Status", status_options)

search_term = st.sidebar.text_input("Search product name")

filtered_df = df.copy()
if selected_category != "All":
    filtered_df = filtered_df[filtered_df["category"] == selected_category]
if selected_supplier != "All":
    filtered_df = filtered_df[filtered_df["supplier"] == selected_supplier]
if selected_status != "All":
    filtered_df = filtered_df[filtered_df["stock_status"] == selected_status]
if search_term:
    filtered_df = filtered_df[
        filtered_df["product_name"].str.contains(search_term, case=False, na=False)
    ]

st.sidebar.markdown("---")
st.sidebar.caption("Data source: data/inventory_data.csv")
st.sidebar.caption("Sentiment engine: TextBlob")

# ----------------------------------------------------------------------
# HEADER
# ----------------------------------------------------------------------
st.title("📦 Inventory Management Dashboard")
st.markdown(
    "Track stock levels, monitor reorder alerts, and analyze supplier "
    "feedback sentiment — all in one place."
)

# ----------------------------------------------------------------------
# KPI CARDS
# ----------------------------------------------------------------------
total_products = filtered_df["product_id"].nunique()
total_stock_units = int(filtered_df["stock_quantity"].sum())
total_stock_value = filtered_df["stock_value"].sum()
low_stock_count = (filtered_df["stock_status"] == "Low Stock").sum()
out_of_stock_count = (filtered_df["stock_status"] == "Out of Stock").sum()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Products", f"{total_products}")
k2.metric("Total Units in Stock", f"{total_stock_units:,}")
k3.metric("Total Stock Value", f"${total_stock_value:,.2f}")
k4.metric("Low Stock Items", f"{low_stock_count}", delta_color="inverse")
k5.metric("Out of Stock", f"{out_of_stock_count}", delta_color="inverse")

st.markdown("---")

# ----------------------------------------------------------------------
# CHARTS ROW 1
# ----------------------------------------------------------------------
c1, c2 = st.columns(2)

with c1:
    st.subheader("Stock Quantity by Category")
    cat_stock = filtered_df.groupby("category", as_index=False)["stock_quantity"].sum()
    fig1 = px.bar(
        cat_stock,
        x="category",
        y="stock_quantity",
        color="category",
        text="stock_quantity",
        title="Total Units by Category",
    )
    fig1.update_layout(showlegend=False)
    st.plotly_chart(fig1, use_container_width=True)

with c2:
    st.subheader("Stock Value Distribution")
    fig2 = px.pie(
        filtered_df,
        names="category",
        values="stock_value",
        title="Stock Value Share by Category",
        hole=0.4,
    )
    st.plotly_chart(fig2, use_container_width=True)

# ----------------------------------------------------------------------
# CHARTS ROW 2
# ----------------------------------------------------------------------
c3, c4 = st.columns(2)

with c3:
    st.subheader("Price vs Stock Quantity")
    fig3 = px.scatter(
        filtered_df,
        x="unit_price",
        y="stock_quantity",
        color="stock_status",
        size="stock_value",
        hover_name="product_name",
        title="Unit Price vs Quantity on Hand",
    )
    st.plotly_chart(fig3, use_container_width=True)

with c4:
    st.subheader("Stock Status Breakdown")
    status_count = filtered_df["stock_status"].value_counts().reset_index()
    status_count.columns = ["stock_status", "count"]
    fig4 = px.bar(
        status_count,
        x="stock_status",
        y="count",
        color="stock_status",
        text="count",
        title="Number of Products by Stock Status",
        color_discrete_map={
            "In Stock": "#2ecc71",
            "Low Stock": "#f39c12",
            "Out of Stock": "#e74c3c",
        },
    )
    fig4.update_layout(showlegend=False)
    st.plotly_chart(fig4, use_container_width=True)

st.markdown("---")

# ----------------------------------------------------------------------
# LOW STOCK / REORDER ALERT TABLE
# ----------------------------------------------------------------------
st.subheader("🚨 Reorder Alerts")
alert_df = filtered_df[filtered_df["stock_status"].isin(["Low Stock", "Out of Stock"])]
if alert_df.empty:
    st.success("All products are sufficiently stocked. No reorder needed.")
else:
    st.warning(f"{len(alert_df)} product(s) need attention.")
    st.dataframe(
        alert_df[
            ["product_name", "category", "supplier", "stock_quantity",
             "reorder_level", "stock_status"]
        ].sort_values("stock_quantity"),
        use_container_width=True,
        hide_index=True,
    )

st.markdown("---")

# ----------------------------------------------------------------------
# SUPPLIER FEEDBACK SENTIMENT ANALYSIS (TextBlob)
# ----------------------------------------------------------------------
st.subheader("💬 Supplier Feedback Sentiment Analysis")
st.caption("Sentiment computed with TextBlob (polarity: -1 negative → +1 positive)")

s1, s2 = st.columns([1, 1])

with s1:
    sentiment_count = filtered_df["sentiment"].value_counts().reset_index()
    sentiment_count.columns = ["sentiment", "count"]
    fig5 = px.pie(
        sentiment_count,
        names="sentiment",
        values="count",
        title="Feedback Sentiment Distribution",
        color="sentiment",
        color_discrete_map={
            "Positive": "#2ecc71",
            "Neutral": "#95a5a6",
            "Negative": "#e74c3c",
        },
    )
    st.plotly_chart(fig5, use_container_width=True)

with s2:
    fig6 = px.scatter(
        filtered_df,
        x="polarity",
        y="subjectivity",
        color="sentiment",
        hover_name="product_name",
        hover_data=["supplier"],
        title="Polarity vs Subjectivity by Feedback",
        color_discrete_map={
            "Positive": "#2ecc71",
            "Neutral": "#95a5a6",
            "Negative": "#e74c3c",
        },
    )
    st.plotly_chart(fig6, use_container_width=True)

st.markdown("#### Feedback Detail")
st.dataframe(
    filtered_df[
        ["product_name", "supplier", "supplier_feedback",
         "polarity", "subjectivity", "sentiment"]
    ].sort_values("polarity"),
    use_container_width=True,
    hide_index=True,
)

# ----------------------------------------------------------------------
# RAW DATA (EXPANDABLE)
# ----------------------------------------------------------------------
with st.expander("🔍 View Full Inventory Table"):
    st.dataframe(filtered_df, use_container_width=True, hide_index=True)

st.markdown("---")
st.caption("Built with Streamlit, Plotly, and TextBlob | Inventory Management Dashboard")
