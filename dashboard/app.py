"""
Customer Churn Analysis Dashboard
Streamlit Application for Interactive Data Exploration
"""

import sys
sys.path.append('../src')

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

from data_loader import DataLoader
from sql_executor import SQLExecutor
from analysis import ChurnAnalyzer

# Page config
st.set_page_config(
    page_title="Customer Churn Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .insight-box {
        background-color: #e8f4f8;
        padding: 1rem;
        border-left: 4px solid #1f77b4;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Load data (cached)
@st.cache_data
def load_data():
    loader = DataLoader()
    return loader.load_from_db()

@st.cache_resource
def get_executor():
    return SQLExecutor()

# Main app
def main():
    st.markdown('<div class="main-header">📊 Customer Churn Analysis Dashboard</div>', 
                unsafe_allow_html=True)
    
    # Load data
    with st.spinner('Loading data...'):
        df = load_data()
        executor = get_executor()
        analyzer = ChurnAnalyzer(df)
    
    # Sidebar
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Select View",
        ["Overview", "Churn Analysis", "Customer Segments", "Opportunities", "SQL Queries"]
    )
    
    # Page routing
    if page == "Overview":
        show_overview(df, executor)
    elif page == "Churn Analysis":
        show_churn_analysis(df, analyzer)
    elif page == "Customer Segments":
        show_segments(df, analyzer)
    elif page == "Opportunities":
        show_opportunities(df, analyzer)
    elif page == "SQL Queries":
        show_sql_queries(executor)


def show_overview(df, executor):
    """Overview dashboard page."""
    st.header("📈 Business Overview")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    total_customers = len(df)
    churned = df['Churn'].sum()
    churn_rate = df['Churn'].mean() * 100
    monthly_revenue = df['MonthlyCharges'].sum()
    
    with col1:
        st.metric("Total Customers", f"{total_customers:,}")
    with col2:
        st.metric("Churned Customers", f"{churned:,}", 
                 delta=f"-{churn_rate:.1f}%", delta_color="inverse")
    with col3:
        st.metric("Churn Rate", f"{churn_rate:.2f}%")
    with col4:
        st.metric("Monthly Revenue", f"${monthly_revenue:,.0f}")
    
    st.markdown("---")
    
    # Churn distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Churn Distribution")
        churn_counts = df['Churn'].value_counts()
        fig = px.pie(
            values=churn_counts.values,
            names=['Retained', 'Churned'],
            color_discrete_sequence=['#2ecc71', '#e74c3c']
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Churn by Contract Type")
        contract_churn = executor.get_churn_rate_by_contract()
        fig = px.bar(
            contract_churn,
            x='Contract',
            y='churn_rate_pct',
            color='churn_rate_pct',
            color_continuous_scale='Reds',
            labels={'churn_rate_pct': 'Churn Rate (%)'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Revenue impact
    st.markdown("---")
    st.subheader("💰 Revenue Impact Analysis")
    revenue_impact = executor.get_revenue_impact_analysis()
    st.dataframe(revenue_impact, use_container_width=True)


def show_churn_analysis(df, analyzer):
    """Churn analysis page."""
    st.header("🔍 Churn Pattern Analysis")
    
    # Churn drivers
    st.subheader("Top Churn Drivers")
    churn_drivers = analyzer.calculate_churn_drivers()
    
    top_10 = churn_drivers.head(10)
    fig = px.bar(
        top_10,
        x='Correlation',
        y='Feature',
        orientation='h',
        color='Correlation',
        color_continuous_scale='RdYlGn_r',
        labels={'Correlation': 'Correlation with Churn'}
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Tenure analysis
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Churn by Tenure")
        tenure_bins = [0, 12, 24, 48, 100]
        tenure_labels = ['0-12m', '12-24m', '24-48m', '48m+']
        df['TenureGroup'] = pd.cut(df['tenure'], bins=tenure_bins, labels=tenure_labels)
        tenure_churn = df.groupby('TenureGroup')['Churn'].mean() * 100
        
        fig = px.line(
            x=tenure_labels,
            y=tenure_churn.values,
            markers=True,
            labels={'x': 'Tenure Group', 'y': 'Churn Rate (%)'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Service Adoption Impact")
        service_churn = df.groupby('ServiceCount')['Churn'].mean() * 100
        
        fig = px.bar(
            x=service_churn.index,
            y=service_churn.values,
            labels={'x': 'Number of Services', 'y': 'Churn Rate (%)'},
            color=service_churn.values,
            color_continuous_scale='Reds'
        )
        st.plotly_chart(fig, use_container_width=True)


def show_segments(df, analyzer):
    """Customer segmentation page."""
    st.header("👥 Customer Segmentation")
    
    # RFM segmentation
    df_rfm = analyzer.segment_customers_rfm()
    
    # Segment distribution
    st.subheader("RFM Segment Distribution")
    segment_counts = df_rfm['RFM_Segment'].value_counts()
    
    fig = px.bar(
        x=segment_counts.index,
        y=segment_counts.values,
        labels={'x': 'Segment', 'y': 'Number of Customers'},
        color=segment_counts.values,
        color_continuous_scale='Viridis'
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Segment analysis
    st.markdown("---")
    st.subheader("Segment Performance")
    
    segment_analysis = df_rfm.groupby('RFM_Segment').agg({
        'Churn': ['mean', 'count'],
        'MonthlyCharges': 'mean',
        'tenure': 'mean'
    }).round(2)
    
    segment_analysis.columns = ['Churn_Rate', 'Count', 'Avg_Revenue', 'Avg_Tenure']
    segment_analysis['Churn_Rate_Pct'] = segment_analysis['Churn_Rate'] * 100
    
    st.dataframe(
        segment_analysis[['Count', 'Churn_Rate_Pct', 'Avg_Revenue', 'Avg_Tenure']],
        use_container_width=True
    )
    
    # High-value vs At-risk
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("**Champions & Loyal Customers**")
        high_value = df_rfm[df_rfm['RFM_Segment'].isin(['Champions', 'Loyal'])]
        st.metric("Count", f"{len(high_value):,}")
        st.metric("Churn Rate", f"{high_value['Churn'].mean()*100:.2f}%")
        st.metric("Monthly Revenue", f"${high_value['MonthlyCharges'].sum():,.0f}")
    
    with col2:
        st.warning("**At-Risk Customers**")
        at_risk = df_rfm[df_rfm['RFM_Segment'] == 'At Risk']
        st.metric("Count", f"{len(at_risk):,}")
        st.metric("Churn Rate", f"{at_risk['Churn'].mean()*100:.2f}%")
        st.metric("Revenue at Risk", f"${at_risk['MonthlyCharges'].sum():,.0f}")


def show_opportunities(df, analyzer):
    """Retention opportunities page."""
    st.header("💡 Retention Opportunities")
    
    opportunities = analyzer.identify_retention_opportunities()
    
    # Opportunity 1: Service Bundling
    st.subheader("1. Service Bundling Program")
    opp1 = opportunities['service_bundling']
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Affected Customers", f"{opp1['affected_customers']:,}")
    with col2:
        st.metric("Current Churn Rate", f"{opp1['single_service_churn']*100:.1f}%")
    with col3:
        st.metric("Target Churn Rate", f"{opp1['multi_service_churn']*100:.1f}%")
    
    st.markdown(f"""
    **Potential Impact**: {opp1['potential_improvement']*100:.1f}% churn reduction
    
    **Strategy**:
    - Offer 20% discount on additional services for 6 months
    - Create pre-packaged bundles (Internet + Security)
    - Highlight value-add in customer communications
    """)
    
    # Opportunity 2: Contract Conversion
    st.markdown("---")
    st.subheader("2. Contract Conversion Campaign")
    opp2 = opportunities['contract_conversion']
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Affected Customers", f"{opp2['affected_customers']:,}")
    with col2:
        st.metric("Monthly Contract Churn", f"{opp2['monthly_churn']*100:.1f}%")
    with col3:
        st.metric("Annual Contract Churn", f"{opp2['annual_churn']*100:.1f}%")
    
    st.markdown(f"""
    **Potential Impact**: {opp2['potential_improvement']*100:.1f}% churn reduction
    
    **Strategy**:
    - Offer 2 months free for 1-year commitment
    - Waive activation fees for contract upgrades
    - Create urgency with limited-time offers
    """)
    
    # Opportunity 3: Early Intervention
    st.markdown("---")
    st.subheader("3. New Customer Onboarding Program")
    opp3 = opportunities['early_intervention']
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Affected Customers", f"{opp3['affected_customers']:,}")
    with col2:
        st.metric("Early Churn Rate", f"{opp3['early_churn_rate']*100:.1f}%")
    with col3:
        st.metric("Risk Multiplier", f"{opp3['risk_multiplier']:.1f}x")
    
    st.markdown("""
    **Strategy**:
    - Week 1: Welcome call + setup assistance
    - Month 1: Check-in survey + quick issue resolution
    - Month 3: Usage review + personalized recommendations
    """)


def show_sql_queries(executor):
    """SQL queries page."""
    st.header("🗄️ SQL Query Examples")
    
    st.info("This page demonstrates SQL-based analysis capabilities")
    
    # Query selection
    query_type = st.selectbox(
        "Select Query",
        ["Churn by Contract", "Churn by Tenure", "High-Risk Customers", 
         "Revenue Impact", "Service Adoption", "Pricing Tiers"]
    )
    
    if query_type == "Churn by Contract":
        st.code("""
SELECT 
    Contract,
    COUNT(*) as total_customers,
    SUM(Churn) as churned_customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate_pct
FROM customers
GROUP BY Contract
ORDER BY churn_rate_pct DESC;
        """, language='sql')
        result = executor.get_churn_rate_by_contract()
        
    elif query_type == "Churn by Tenure":
        st.code("""
SELECT 
    CASE 
        WHEN tenure <= 12 THEN '0-12 months'
        WHEN tenure <= 24 THEN '13-24 months'
        WHEN tenure <= 48 THEN '25-48 months'
        ELSE '48+ months'
    END as tenure_group,
    COUNT(*) as customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate_pct
FROM customers
GROUP BY tenure_group;
        """, language='sql')
        result = executor.get_churn_rate_by_tenure_group()
        
    elif query_type == "High-Risk Customers":
        st.code("""
SELECT 
    customerID, tenure, Contract, 
    ServiceCount, MonthlyCharges
FROM customers
WHERE 
    tenure < 12 
    AND Contract = 'Month-to-month'
    AND ServiceCount <= 2
LIMIT 100;
        """, language='sql')
        result = executor.get_high_risk_customers()
        
    elif query_type == "Revenue Impact":
        st.code("""
SELECT 
    Churn,
    COUNT(*) as customer_count,
    ROUND(SUM(MonthlyCharges), 2) as total_monthly_revenue
FROM customers
GROUP BY Churn;
        """, language='sql')
        result = executor.get_revenue_impact_analysis()
        
    elif query_type == "Service Adoption":
        st.code("""
SELECT 
    ServiceCount,
    COUNT(*) as customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate_pct
FROM customers
GROUP BY ServiceCount
ORDER BY ServiceCount;
        """, language='sql')
        result = executor.get_service_adoption_analysis()
        
    else:  # Pricing Tiers
        st.code("""
SELECT 
    CASE 
        WHEN MonthlyCharges < 30 THEN 'Low ($0-30)'
        WHEN MonthlyCharges < 60 THEN 'Medium ($30-60)'
        WHEN MonthlyCharges < 90 THEN 'High ($60-90)'
        ELSE 'Premium ($90+)'
    END as price_tier,
    COUNT(*) as customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate_pct
FROM customers
GROUP BY price_tier;
        """, language='sql')
        result = executor.get_pricing_tier_analysis()
    
    st.subheader("Query Results")
    st.dataframe(result, use_container_width=True)


if __name__ == "__main__":
    main()
