import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import numpy as np

st.set_page_config(layout="wide", page_title="E-Commerce Sales Dashboard")

@st.cache_data
def load_and_clean_data(file_path):
    """
    Loads the e-commerce sales data, performs cleaning, and feature engineering.
    """
    try:
        df = pd.read_csv(file_path, encoding='ISO-8859-1')
    except Exception as e:
        st.error(f"Error loading data: {e}. Please ensure 'E_commerce_data.csv' is in the same directory.")
        st.stop()

    
    df.columns = df.columns.str.strip() 

    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'], errors='coerce')
   
    df.dropna(subset=['InvoiceDate'], inplace=True)

    
    df['Description'].fillna('Unknown Product', inplace=True)
    
    df.dropna(subset=['CustomerID'], inplace=True)
    
    df['CustomerID'] = df['CustomerID'].astype(int)
    
    df = df[df['Quantity'] > 0]
    df = df[df['UnitPrice'] > 0]
    
    df['Sales'] = df['Quantity'] * df['UnitPrice']

    payment_methods = ['Credit Card', 'Debit Card', 'PayPal', 'Bank Transfer']
    df['PaymentMethod'] = np.random.choice(payment_methods, size=len(df))

    
    df['Profit'] = df['Sales'] * 0.20 

    return df

df = load_and_clean_data('E_commerce_data.csv')

if df.empty:
    st.warning("No data to display after cleaning. Please check your CSV file and data cleaning steps.")
    st.stop()


st.title("🛍️ E-Commerce Sales Data Analysis Dashboard")


st.sidebar.header("Dashboard Filters")

min_date = df['InvoiceDate'].min().date()
max_date = df['InvoiceDate'].max().date()
start_date, end_date = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

start_datetime = datetime.combine(start_date, datetime.min.time())
end_datetime = datetime.combine(end_date, datetime.max.time())

filtered_df = df[(df['InvoiceDate'] >= start_datetime) & (df['InvoiceDate'] <= end_datetime)]

all_countries = ['All'] + sorted(filtered_df['Country'].unique().tolist())
selected_country = st.sidebar.selectbox("Select Country", all_countries)

if selected_country != 'All':
    filtered_df = filtered_df[filtered_df['Country'] == selected_country]


if filtered_df.empty:
    st.warning("No data available for the selected filters. Please adjust your selections.")
    st.stop()

st.subheader("Key Performance Indicators (KPIs)")
col1, col2, col3 = st.columns(3)

total_sales = filtered_df['Sales'].sum()
total_orders = filtered_df['InvoiceNo'].nunique()
total_customers = filtered_df['CustomerID'].nunique()

with col1:
    st.metric(label="Total Sales", value=f"₹{total_sales:,.2f}")
with col2:
    st.metric(label="Total Orders", value=f"{total_orders:,}")
with col3:
    st.metric(label="Total Customers", value=f"{total_customers:,}")

st.markdown("---")


st.subheader("Sales Trends and Product Performance")
col4, col5 = st.columns(2)

with col4:
    st.markdown("#### Top 10 Selling Products")

    top_products = filtered_df.groupby('Description')['Sales'].sum().nlargest(10).reset_index()
    fig_top_products = px.bar(
        top_products,
        x='Sales',
        y='Description',
        orientation='h',
        title='Top 10 Products by Sales',
        labels={'Sales': 'Total Sales (₹)', 'Description': 'Product Name'},
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    fig_top_products.update_layout(yaxis={'categoryorder':'total ascending'}) 
    st.plotly_chart(fig_top_products, use_container_width=True)

with col5:
    st.markdown("#### Monthly Sales Trend")
    
    filtered_df['YearMonth'] = filtered_df['InvoiceDate'].dt.to_period('M').astype(str)
    monthly_sales = filtered_df.groupby('YearMonth')['Sales'].sum().reset_index()
    
    monthly_sales['SortKey'] = pd.to_datetime(monthly_sales['YearMonth'])
    monthly_sales = monthly_sales.sort_values('SortKey')

    fig_monthly_sales = px.line(
        monthly_sales,
        x='YearMonth',
        y='Sales',
        title='Monthly Sales Trend',
        labels={'YearMonth': 'Month', 'Sales': 'Total Sales (₹)'},
        markers=True,
        color_discrete_sequence=px.colors.qualitative.Dark24
    )
    fig_monthly_sales.update_traces(mode='lines+markers')
    fig_monthly_sales.update_xaxes(tickangle=45)
    st.plotly_chart(fig_monthly_sales, use_container_width=True)

st.markdown("---")


st.subheader("Geographical and Payment Insights")
col6, col7 = st.columns(2)

with col6:
    st.markdown("#### Revenue by Country")
    
    country_sales = filtered_df.groupby('Country')['Sales'].sum().nlargest(10).reset_index() 
    fig_country_sales = px.bar(
        country_sales,
        x='Country',
        y='Sales',
        title='Top Countries by Revenue',
        labels={'Country': 'Country', 'Sales': 'Total Sales (₹)'},
        color='Country', 
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    st.plotly_chart(fig_country_sales, use_container_width=True)

with col7:
    st.markdown("#### Payment Method Distribution")
    
    payment_method_counts = filtered_df['PaymentMethod'].value_counts().reset_index()
    payment_method_counts.columns = ['PaymentMethod', 'Count']
    fig_payment_methods = px.pie(
        payment_method_counts,
        values='Count',
        names='PaymentMethod',
        title='Distribution of Payment Methods',
        hole=0.3, 
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    fig_payment_methods.update_traces(textposition='inside', textinfo='percent+label')
    st.plotly_chart(fig_payment_methods, use_container_width=True)

st.markdown("---")

st.subheader("Raw Data View")
if st.checkbox("Show Raw Data"):
    st.dataframe(filtered_df)

