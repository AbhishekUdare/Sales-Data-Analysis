
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# Custom Dashboard Styling

st.markdown("""
<style>
.main {
    background-color: #f5f7fb;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

h1 {
    color: #172554;
}

h2, h3 {
    color: #1e3a8a;
}

[data-testid="stSidebar"] {
    background-color: #eaf0fa;
}
</style>
""", unsafe_allow_html=True)


# Page configuration
st.set_page_config(
    page_title="Sales Analysis Dashboard",
    page_icon="📊",
    layout="wide"
)

# Load dataset
@st.cache_data
def load_data():
    df = pd.read_csv("data/sales_data.csv")
    df["Date"] = pd.to_datetime(df["Date"])
    df["Revenue"] = df["Quantity"] * df["Price"]
    return df

df = load_data()

# Dashboard title
st.title("📊 Sales Data Analysis Dashboard")
st.write("Analyze sales performance and business insights.")

# Sidebar filters
st.sidebar.header("Filter Sales Data")

regions = st.sidebar.multiselect(
    "Select Region",
    df["Region"].unique(),
    default=list(df["Region"].unique())
)

categories = st.sidebar.multiselect(
    "Select Category",
    df["Category"].unique(),
    default=list(df["Category"].unique())
)

# Date filter
st.sidebar.subheader("Date Filter")

start_date = st.sidebar.date_input(
    "Start Date",
    df["Date"].min().date()
)

end_date = st.sidebar.date_input(
    "End Date",
    df["Date"].max().date()
)


filtered_df = df[
    (df["Region"].isin(regions)) &
    (df["Category"].isin(categories)) &
    (df["Date"].dt.date >= start_date) &
    (df["Date"].dt.date <= end_date)
]


# KPI calculations
total_sales = filtered_df["Revenue"].sum()
total_orders = filtered_df["Order_ID"].nunique()
total_quantity = filtered_df["Quantity"].sum()
average_sales = (
    total_sales / total_orders if total_orders else 0
)

# KPI display
st.subheader("Business Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Revenue", f"₹{total_sales:,.0f}")
col2.metric("Total Orders", total_orders)
col3.metric("Products Sold", total_quantity)
col4.metric("Average Order Value", f"₹{average_sales:,.0f}")

st.divider()

# Monthly sales analysis
st.subheader("Monthly Revenue Analysis")

monthly_sales = (
    filtered_df.groupby(filtered_df["Date"].dt.to_period("M"))["Revenue"]
    .sum()
)

monthly_sales.index = monthly_sales.index.astype(str)

fig, ax = plt.subplots()
monthly_sales.plot(kind="line", marker="o", ax=ax)
ax.set_xlabel("Month")
ax.set_ylabel("Revenue (₹)")
ax.set_title("Monthly Revenue")
ax.grid(True)

st.pyplot(fig)
plt.close(fig)

# Category analysis
col1, col2 = st.columns(2)

with col1:
    st.subheader("Category-wise Sales")
    category_sales = filtered_df.groupby("Category")["Revenue"].sum()
    st.bar_chart(category_sales)

with col2:
    st.subheader("Region-wise Sales")
    region_sales = filtered_df.groupby("Region")["Revenue"].sum()
    st.bar_chart(region_sales)

# Top selling products
st.subheader("Top Selling Products")

top_products = (
    filtered_df.groupby("Product")["Quantity"]
    .sum()
    .sort_values(ascending=False)
)

st.bar_chart(top_products.head(5))

# Raw data
st.subheader("Sales Data")
st.dataframe(filtered_df, use_container_width=True)

# Footer
st.caption("Built with Python, Pandas, Matplotlib and Streamlit")

st.subheader("Download Sales Report")

csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download CSV Report",
    data=csv,
    file_name="sales_report.csv",
    mime="text/csv"
)


