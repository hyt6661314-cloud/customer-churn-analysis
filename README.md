# E-commerce Customer Churn Analysis & Retention Strategy Optimization

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Jupyter](https://img.shields.io/badge/Jupyter-Notebook-orange.svg)](https://jupyter.org/)

**A comprehensive data analysis project for TikTok Shop Data Analyst role**

## 📋 Project Overview

This project analyzes customer churn patterns in an e-commerce platform to identify high-risk segments, uncover retention opportunities, and develop data-driven strategies to reduce churn and increase customer lifetime value.

**Key Objectives:**
- Statistical analysis and anomaly detection in business data
- Deep-dive analysis to identify problems and opportunities
- Construction of data analysis systems and metrics frameworks
- Development of actionable retention strategies

## 🎯 Project Highlights

### Business Impact
- **26.5% overall churn rate** identified and analyzed
- **3 major retention opportunities** discovered with quantified impact
- **$300K-500K annual revenue impact** potential through proposed strategies
- **SQL-based metrics system** for ongoing monitoring

### Technical Excellence
- ✅ **Complete data pipeline**: CSV → SQLite → Analysis → Visualization
- ✅ **SQL query library**: 30+ pre-built analytical queries
- ✅ **4 comprehensive Jupyter notebooks** with detailed analysis
- ✅ **Interactive Streamlit dashboard** for business stakeholders
- ✅ **Modular Python codebase** with clean architecture

## 📁 Project Structure

```
customer_churn/
├── data/
│   ├── raw/                    # Original CSV data
│   ├── processed/              # Cleaned and processed data
│   └── churn.db               # SQLite database
│
├── notebooks/                  # Analysis notebooks
│   ├── 01_data_profiling_anomaly_detection.ipynb
│   ├── 02_churn_pattern_analysis.ipynb
│   ├── 03_customer_segmentation_rfm.ipynb
│   └── 04_business_insights_recommendations.ipynb
│
├── sql/                        # SQL queries
│   ├── create_tables.sql
│   ├── analysis_queries.sql
│   └── metrics_dashboard.sql
│
├── src/                        # Source code
│   ├── data_loader.py         # Data loading and preprocessing
│   ├── sql_executor.py        # SQL query execution
│   ├── analysis.py            # Analysis functions
│   └── visualization.py       # Visualization tools
│
├── dashboard/                  # Streamlit dashboard
│   └── app.py
│
├── reports/                    # Business reports
│   ├── executive_summary.md
│   └── technical_report.md
│
├── requirements.txt            # Python dependencies
└── README.md                  # This file
```

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- pip package manager

### Installation

1. **Clone or download the project**
   ```bash
   cd customer_churn
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Verify data is processed**
   ```bash
   cd src
   python data_loader.py
   ```

### Running the Analysis

#### Option 1: Jupyter Notebooks (Recommended)
```bash
jupyter notebook
```
Navigate to `notebooks/` and open the notebooks in order:
1. `01_data_profiling_anomaly_detection.ipynb`
2. `02_churn_pattern_analysis.ipynb`
3. `03_customer_segmentation_rfm.ipynb`
4. `04_business_insights_recommendations.ipynb`

#### Option 2: Streamlit Dashboard
```bash
cd dashboard
streamlit run app.py
```
Dashboard will open at `http://localhost:8501`

#### Option 3: SQL Queries
```bash
cd src
python sql_executor.py
```

## 📊 Key Findings

### Top 3 Business Insights

#### 1. Service Bundling Impact 🎯
- **Finding**: Customers with multiple services have **28% lower churn rate**
- **Affected Segment**: 2,800+ single-service customers
- **Opportunity**: Service bundling program
- **Potential Impact**: Reduce churn from 41% to 12%

#### 2. Contract Type Correlation 📝
- **Finding**: Month-to-month contracts have **4x higher churn** than annual contracts
- **Affected Segment**: 3,800+ monthly contract customers
- **Opportunity**: Contract conversion campaign
- **Potential Impact**: Reduce churn from 43% to 11%

#### 3. Early Customer Risk ⏰
- **Finding**: First 3 months are **critical period** (1.7x higher churn)
- **Affected Segment**: All new customers
- **Opportunity**: Enhanced onboarding program
- **Potential Impact**: 20% reduction in early-stage churn

## 💡 Strategic Recommendations

### Priority 1: Service Bundling Program
**Target**: Single-service customers  
**Strategy**:
- Offer 20% discount on additional services for 6 months
- Create pre-packaged bundles (Internet + Security)
- Highlight value-add in communications

**Expected Impact**: Save ~600 customers annually

### Priority 2: Contract Conversion Campaign
**Target**: Month-to-month contract holders  
**Strategy**:
- Offer 2 months free for 1-year commitment
- Waive activation fees for upgrades
- Create urgency with limited-time offers

**Expected Impact**: Save ~800 customers annually

### Priority 3: New Customer Onboarding
**Target**: Customers with tenure ≤ 3 months  
**Strategy**:
- Week 1: Welcome call + setup assistance
- Month 1: Check-in survey + quick resolution
- Month 3: Usage review + recommendations

**Expected Impact**: Reduce early churn by 30%

## 📈 Technical Approach

### Data Analysis Pipeline
```
CSV Data → SQLite Database → EDA & Cleaning → Statistical Analysis
           ↓
    Feature Engineering → Segmentation (RFM) → Anomaly Detection
           ↓
    SQL Queries → Visualization → Business Insights → Dashboard
```

### Key Techniques Used
- **Statistical Analysis**: Correlation analysis, hypothesis testing, IQR/Z-score anomaly detection
- **Customer Segmentation**: RFM analysis, K-Means clustering, behavior-based grouping
- **SQL Analysis**: Complex queries with CTEs, window functions, aggregations
- **Visualization**: Matplotlib, Seaborn, Plotly for interactive charts
- **Business Metrics**: CLV calculation, cohort analysis, revenue impact

## 📝 SQL Query Examples

### High-Risk Customer Identification
```sql
SELECT 
    customerID, tenure, Contract, 
    ServiceCount, MonthlyCharges
FROM customers
WHERE 
    tenure < 12 
    AND Contract = 'Month-to-month'
    AND ServiceCount <= 2
ORDER BY MonthlyCharges DESC
LIMIT 100;
```

### Revenue Impact Analysis
```sql
SELECT 
    Churn,
    COUNT(*) as customers,
    ROUND(SUM(MonthlyCharges), 2) as monthly_revenue,
    ROUND(AVG(TotalCharges), 2) as avg_lifetime_value
FROM customers
GROUP BY Churn;
```

See `sql/analysis_queries.sql` for 30+ more analytical queries.

## 🔧 Technologies Used

- **Python**: pandas, numpy, scikit-learn, scipy
- **Visualization**: matplotlib, seaborn, plotly
- **Database**: SQLite3
- **Dashboard**: Streamlit
- **Notebook**: Jupyter
- **Version Control**: Git

## 📧 Contact

**Xueting Tuo**
- Email: tuox0001@e.ntu.edu.sg
- LinkedIn: [linkedin.com/in/xueting-tuo-554381398](https://linkedin.com/in/xueting-tuo-554381398)
- GitHub: [github.com/hyt6661314-cloud](https://github.com/hyt6661314-cloud)

## 📄 License

This project is licensed under the MIT License.

---

**Project completed**: January 2026  
**For**: TikTok Shop Data Analyst Intern Application  
**Duration**: 3 weeks development time
