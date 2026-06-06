import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# Set page configuration
st.set_page_config(page_title="AI Sales & Operations Dashboard", layout="wide")

# ----------------------------------------------------
# DATA LOADING & GENERATION
# ----------------------------------------------------
@st.cache_data
def load_and_clean_data():
    # Generating a robust mock dataset so the app runs out-of-the-box perfectly
    np.random.seed(42)
    dates = pd.date_range(start="2025-01-01", end="2026-05-31", freq="D")
    categories = ['Electronics', 'Clothing', 'Home & Kitchen', 'Books', 'Agriculture Supplies']
    regions = ['North', 'East', 'West', 'South']
    
    data = {
        'Order_Date': np.random.choice(dates, size=1000),
        'Category': np.random.choice(categories, size=1000),
        'Region': np.random.choice(regions, size=1000),
        'Sales_Amount': np.random.uniform(20.0, 500.0, size=1000).round(2),
        'Quantity': np.random.randint(1, 10, size=1000),
        'Customer_Rating': np.random.uniform(3.0, 5.0, size=1000).round(1),
        'Missing_Field': np.random.choice([np.nan, 'Active', 'Pending'], size=1000, p=[0.1, 0.7, 0.2])
    }
    df = pd.DataFrame(data)
    
    # --- Data Cleaning (Requirement 2) ---
    df['Order_Date'] = pd.to_datetime(df['Order_Date'])
    df['Missing_Field'] = df['Missing_Field'].fillna(df['Missing_Field'].mode()[0])
    df['Profit'] = (df['Sales_Amount'] * 0.3).round(2)
    
    return df

df_raw = load_and_clean_data()

# ----------------------------------------------------
# INTERACTIVE SIDEBAR FILTERS (Requirement 5)
# ----------------------------------------------------
st.sidebar.header("🎯 Interactive Filters")
all_regions = ["All"] + list(df_raw['Region'].unique())
selected_region = st.sidebar.selectbox("Select Region", all_regions)

all_categories = ["All"] + list(df_raw['Category'].unique())
selected_category = st.sidebar.selectbox("Select Product Category", all_categories)

# Filter Dataframe
df_filtered = df_raw.copy()
if selected_region != "All":
    df_filtered = df_filtered[df_filtered['Region'] == selected_region]
if selected_category != "All":
    df_filtered = df_filtered[df_filtered['Category'] == selected_category]

# ----------------------------------------------------
# MAIN DASHBOARD INTERFACE
# ----------------------------------------------------
st.title("📊 AI Dashboard: Enterprise Sales Performance")

# --- Section 1: Dataset Overview & Cleaning (Requirement 1 & 2) ---
with st.expander("🔍 Dataset Overview & Automated Data Cleaning Logs", expanded=True):
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Cleaned Dataset Preview (First 5 Rows):**")
        st.dataframe(df_filtered.head())
    with col2:
        st.markdown("**Data Cleaning Assessment Profile:**")
        cleaning_summary = {
            "Action Implemented": ["Datetime Standardization", "Missing Categorical Imputation", "Profit Calculation"],
            "Target Field": ["Order_Date", "Missing_Field", "Profit"],
            "Status": ["Complete", "Complete (Filled with Mode)", "Engineered Column"]
        }
        st.table(pd.DataFrame(cleaning_summary))

# --- Section 2: Key Metrics / KPIs (Requirement 3) ---
st.markdown("### 📈 Key Performance Metrics")
kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric(label="Total Revenue", value=f"${df_filtered['Sales_Amount'].sum():,.2f}")
kpi2.metric(label="Total Net Profit", value=f"${df_filtered['Profit'].sum():,.2f}")
kpi3.metric(label="Units Sold", value=f"{df_filtered['Quantity'].sum():,}")
kpi4.metric(label="Avg Customer Rating", value=f"{df_filtered['Customer_Rating'].mean():.2f} ⭐")

st.markdown("---")

# --- Section 3: Visualizations (Requirement 4 - At least 5 Charts) ---
st.markdown("### 📊 Analytics & Visualizations")
row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    st.markdown("#### 1. Revenue Trajectory (Timeline Trend)")
    df_trend = df_filtered.groupby(df_filtered['Order_Date'].dt.to_period('M'))['Sales_Amount'].sum().reset_index()
    df_trend['Order_Date'] = df_trend['Order_Date'].astype(str)
    st.plotly_chart(px.line(df_trend, x='Order_Date', y='Sales_Amount', markers=True), use_container_width=True)

with row1_col2:
    st.markdown("#### 2. Regional Market Share (Composition)")
    df_region = df_filtered.groupby('Region')['Sales_Amount'].sum().reset_index()
    st.plotly_chart(px.pie(df_region, values='Sales_Amount', names='Region', hole=0.4), use_container_width=True)

row2_col1, row2_col2 = st.columns(2)

with row2_col1:
    st.markdown("#### 3. Category Volume vs Profit (Comparison)")
    df_cat = df_filtered.groupby('Category')[['Sales_Amount', 'Profit']].sum().reset_index()
    st.plotly_chart(px.bar(df_cat, x='Category', y=['Sales_Amount', 'Profit'], barmode='group'), use_container_width=True)

with row2_col2:
    st.markdown("#### 4. Sales Distribution Spread")
    st.plotly_chart(px.histogram(df_filtered, x='Sales_Amount', nbins=30, marginal="box"), use_container_width=True)

st.markdown("#### 5. Order Value vs Customer Satisfaction Density")
st.plotly_chart(px.scatter(df_filtered, x='Sales_Amount', y='Customer_Rating', color='Category', size='Quantity'), use_container_width=True)