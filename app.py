
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Retail Sales Analytics",
    page_icon="📊",
    layout="wide"
)

# Load dataset
DATA_PATH = (
    Path(__file__).resolve().parent.parent
    / "DataAnalytics-L1-EDARetailSales"
    / "retail_sales_dataset.csv"
)

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH)
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    return df

st.title("📊 Retail Sales Analytics Dashboard")
st.markdown("### Explore retail sales data and business insights")

try:
    df = load_data()

    # Sidebar filters
    st.sidebar.header("Dashboard Filters")

    categories = ["All"] + sorted(
        df["Product Category"].dropna().unique().tolist()
    )
    selected_category = st.sidebar.selectbox(
        "Product Category", categories
    )

    genders = ["All"] + sorted(
        df["Gender"].dropna().unique().tolist()
    )
    selected_gender = st.sidebar.selectbox(
        "Gender", genders
    )

    filtered = df.copy()

    if selected_category != "All":
        filtered = filtered[
            filtered["Product Category"] == selected_category
        ]

    if selected_gender != "All":
        filtered = filtered[filtered["Gender"] == selected_gender]

    # KPI metrics
    total_sales = filtered["Total Amount"].sum()
    transactions = filtered["Transaction ID"].nunique()
    avg_sales = filtered["Total Amount"].mean()
    total_quantity = filtered["Quantity"].sum()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Sales", f"₹{total_sales:,.0f}")
    col2.metric("Transactions", f"{transactions:,}")
    col3.metric("Average Sale", f"₹{avg_sales:,.2f}")
    col4.metric("Units Sold", f"{total_quantity:,}")

    st.divider()

    # Sales by category
    st.subheader("Sales by Product Category")

    category_sales = (
        filtered.groupby("Product Category")["Total Amount"]
        .sum()
        .reset_index()
    )

    fig1 = px.bar(
        category_sales,
        x="Product Category",
        y="Total Amount",
        color="Product Category",
        title="Revenue by Product Category"
    )
    st.plotly_chart(fig1, use_container_width=True)

    # Sales trend
    st.subheader("Sales Trend Over Time")

    daily_sales = (
        filtered.dropna(subset=["Date"])
        .groupby("Date")["Total Amount"]
        .sum()
        .reset_index()
    )

    fig2 = px.line(
        daily_sales,
        x="Date",
        y="Total Amount",
        markers=True,
        title="Daily Sales Trend"
    )
    st.plotly_chart(fig2, use_container_width=True)

    # Gender analysis
    st.subheader("Customer Gender Analysis")

    gender_sales = (
        filtered.groupby("Gender")["Total Amount"]
        .sum()
        .reset_index()
    )

    fig3 = px.pie(
        gender_sales,
        names="Gender",
        values="Total Amount",
        title="Sales Distribution by Gender"
    )
    st.plotly_chart(fig3, use_container_width=True)

    # Data preview
    with st.expander("View Retail Sales Dataset"):
        st.dataframe(filtered, use_container_width=True)

except FileNotFoundError:
    st.error(f"Dataset not found: {DATA_PATH}")
    st.info("Please check the dataset folder and filename.")

except Exception as e:
    st.error(f"Something went wrong: {e}")

st.caption("Retail Sales Analysis | Oasis Infobyte Data Analytics Internship")
