
import streamlit as st
import pandas as pd
import plotly.express as px

# Page setup
st.set_page_config(
    page_title="EDA on Retail Sales Analytics",
    page_icon="📊",
    layout="wide"
)

# Custom styling
st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}
h1 {
    color: #17365D;
}
</style>
""", unsafe_allow_html=True)

# Load dataset
@st.cache_data
def load_data():
    df = pd.read_csv("retail_sales_dataset.csv")
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    return df

try:
    df = load_data()

    # Header
    st.title("📊 EDA on Retail Sales Data")
    st.subheader("Exploratory Data Analysis of Retail Sales Data")
    st.markdown(
        "### Data-driven insights into retail sales performance"
    )

    st.divider()

    # Sidebar filters
    st.sidebar.title("Dashboard Filters")

    category = st.sidebar.selectbox(
        "Select Product Category",
        ["All"] + sorted(df["Product Category"].dropna().unique())
    )

    gender = st.sidebar.selectbox(
        "Select Gender",
        ["All"] + sorted(df["Gender"].dropna().unique())
    )

    filtered = df.copy()

    if category != "All":
        filtered = filtered[
            filtered["Product Category"] == category
        ]

    if gender != "All":
        filtered = filtered[
            filtered["Gender"] == gender
        ]

    # KPI Cards
    st.subheader("Exploratory Data Analysis of Retail Sales Data")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Sales",
        f"₹{filtered['Total Amount'].sum():,.0f}"
    )

    c2.metric(
        "Transactions",
        f"{filtered['Transaction ID'].nunique():,}"
    )

    c3.metric(
        "Average Sales",
        f"₹{filtered['Total Amount'].mean():,.2f}"
    )

    c4.metric(
        "Total Quantity",
        f"{filtered['Quantity'].sum():,}"
    )

    st.divider()

    # Category analysis
    st.subheader("🛍️ Sales by Product Category")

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
        title="Revenue by Product Category",
        text_auto=True
    )

    st.plotly_chart(fig1, use_container_width=True)

    # Monthly sales trend
    st.subheader("📈 Sales Trend")

    date_data = filtered.dropna(subset=["Date"]).copy()
    date_data["Month"] = date_data["Date"].dt.to_period("M").astype(str)

    monthly_sales = (
        date_data.groupby("Month")["Total Amount"]
        .sum()
        .reset_index()
    )

    fig2 = px.line(
        monthly_sales,
        x="Month",
        y="Total Amount",
        markers=True,
        title="Monthly Sales Performance"
    )

    st.plotly_chart(fig2, use_container_width=True)

    # Gender analysis
    st.subheader("👥 Sales by Gender")

    gender_sales = (
        filtered.groupby("Gender")["Total Amount"]
        .sum()
        .reset_index()
    )

    fig3 = px.pie(
        gender_sales,
        names="Gender",
        values="Total Amount",
        hole=0.4,
        title="Sales Distribution by Gender"
    )

    st.plotly_chart(fig3, use_container_width=True)

    # Customer analysis
    st.subheader("🏆 Top 10 Customers")

    top_customers = (
        filtered.groupby("Customer ID")["Total Amount"]
        .sum()
        .nlargest(10)
        .reset_index()
    )

    fig4 = px.bar(
        top_customers,
        x="Customer ID",
        y="Total Amount",
        title="Top 10 Customers by Spending",
        color="Total Amount"
    )

    st.plotly_chart(fig4, use_container_width=True)

    # Dataset
    with st.expander("View Dataset"):
        st.dataframe(filtered, use_container_width=True)

    st.divider()

    st.markdown(
        "**Project:** Retail Sales Analysis | "
        "**Internship:** Oasis Infobyte"
    )

except FileNotFoundError:
    st.error(
        "Dataset not found! Keep app.py and "
        "retail_sales_dataset.csv in the same folder."
    )

except Exception as e:
    st.error(f"Error: {e}")
