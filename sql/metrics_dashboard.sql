-- Metrics Dashboard Queries
-- Key Performance Indicators (KPIs) for Customer Churn Analysis

-- ==================================================
-- EXECUTIVE SUMMARY METRICS
-- ==================================================

-- North Star Metric: Customer Retention Rate
SELECT 
    'Customer Retention Rate' as metric,
    ROUND((1 - AVG(Churn)) * 100, 2) as value,
    '%' as unit
FROM customers

UNION ALL

-- Churn Rate
SELECT 
    'Overall Churn Rate' as metric,
    ROUND(AVG(Churn) * 100, 2) as value,
    '%' as unit
FROM customers

UNION ALL

-- Total Active Customers
SELECT 
    'Active Customers' as metric,
    COUNT(*) as value,
    'customers' as unit
FROM customers
WHERE Churn = 0

UNION ALL

-- Monthly Revenue
SELECT 
    'Monthly Recurring Revenue' as metric,
    ROUND(SUM(MonthlyCharges), 2) as value,
    '$' as unit
FROM customers
WHERE Churn = 0

UNION ALL

-- Monthly Revenue Lost to Churn
SELECT 
    'Monthly Revenue Lost' as metric,
    ROUND(SUM(MonthlyCharges), 2) as value,
    '$' as unit
FROM customers
WHERE Churn = 1

UNION ALL

-- Average Customer Lifetime Value
SELECT 
    'Avg Customer Lifetime Value' as metric,
    ROUND(AVG(TotalCharges), 2) as value,
    '$' as unit
FROM customers
WHERE Churn = 0;


-- ==================================================
-- TIER 1 METRICS: Primary Business Metrics
-- ==================================================

-- Monthly Churn Rate
CREATE VIEW IF NOT EXISTS v_monthly_churn_rate AS
SELECT 
    ROUND(AVG(Churn) * 100, 2) as monthly_churn_rate,
    COUNT(*) as total_customers,
    SUM(Churn) as churned_customers
FROM customers;

-- Customer Lifetime Value (CLV)
CREATE VIEW IF NOT EXISTS v_customer_lifetime_value AS
SELECT 
    Churn,
    ROUND(AVG(TotalCharges), 2) as avg_clv,
    ROUND(AVG(tenure * MonthlyCharges), 2) as calculated_clv,
    COUNT(*) as customer_count
FROM customers
GROUP BY Churn;

-- Retention Rate by Cohort
CREATE VIEW IF NOT EXISTS v_retention_by_cohort AS
SELECT 
    CASE 
        WHEN tenure <= 12 THEN 'New (0-12m)'
        WHEN tenure <= 36 THEN 'Growing (12-36m)'
        ELSE 'Mature (36m+)'
    END as cohort,
    COUNT(*) as customers,
    ROUND(AVG(CASE WHEN Churn = 0 THEN 1 ELSE 0 END) * 100, 2) as retention_rate
FROM customers
GROUP BY cohort;


-- ==================================================
-- TIER 2 METRICS: Segment-Level Metrics
-- ==================================================

-- Churn Rate by Customer Segment
CREATE VIEW IF NOT EXISTS v_churn_by_segment AS
SELECT 
    Contract as segment_type,
    'Contract' as segment_category,
    COUNT(*) as customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate
FROM customers
GROUP BY Contract

UNION ALL

SELECT 
    CASE 
        WHEN ServiceCount <= 2 THEN 'Low Adoption'
        WHEN ServiceCount <= 4 THEN 'Medium Adoption'
        ELSE 'High Adoption'
    END as segment_type,
    'Service Adoption' as segment_category,
    COUNT(*) as customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate
FROM customers
GROUP BY segment_type

UNION ALL

SELECT 
    CASE 
        WHEN MonthlyCharges < 60 THEN 'Low Value'
        WHEN MonthlyCharges < 90 THEN 'Medium Value'
        ELSE 'High Value'
    END as segment_type,
    'Customer Value' as segment_category,
    COUNT(*) as customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate
FROM customers
GROUP BY segment_type;


-- ==================================================
-- TIER 3 METRICS: Early Warning Indicators
-- ==================================================

-- Service Usage Decline (proxy: low service count)
CREATE VIEW IF NOT EXISTS v_service_decline_risk AS
SELECT 
    'Low Service Adoption' as risk_indicator,
    COUNT(*) as at_risk_customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate,
    'HIGH' as priority
FROM customers
WHERE ServiceCount <= 2 AND Churn = 0;

-- Payment Issues (proxy: electronic check)
CREATE VIEW IF NOT EXISTS v_payment_risk AS
SELECT 
    'Electronic Check Payment' as risk_indicator,
    COUNT(*) as at_risk_customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate,
    'MEDIUM' as priority
FROM customers
WHERE PaymentMethod = 'Electronic check' AND Churn = 0;

-- Short Tenure Risk
CREATE VIEW IF NOT EXISTS v_tenure_risk AS
SELECT 
    'New Customer (<12 months)' as risk_indicator,
    COUNT(*) as at_risk_customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate,
    'HIGH' as priority
FROM customers
WHERE tenure < 12 AND Churn = 0;


-- ==================================================
-- COMPREHENSIVE DASHBOARD VIEW
-- ==================================================

CREATE VIEW IF NOT EXISTS v_executive_dashboard AS
SELECT 
    -- Overall Metrics
    (SELECT COUNT(*) FROM customers WHERE Churn = 0) as active_customers,
    (SELECT COUNT(*) FROM customers WHERE Churn = 1) as churned_customers,
    (SELECT ROUND(AVG(Churn) * 100, 2) FROM customers) as churn_rate_pct,
    
    -- Revenue Metrics
    (SELECT ROUND(SUM(MonthlyCharges), 2) FROM customers WHERE Churn = 0) as active_mrr,
    (SELECT ROUND(SUM(MonthlyCharges), 2) FROM customers WHERE Churn = 1) as lost_mrr,
    (SELECT ROUND(AVG(TotalCharges), 2) FROM customers WHERE Churn = 0) as avg_clv,
    
    -- Risk Indicators
    (SELECT COUNT(*) FROM customers 
     WHERE Churn = 0 AND tenure < 12 AND Contract = 'Month-to-month') as high_risk_count,
    
    -- Opportunities
    (SELECT COUNT(*) FROM customers 
     WHERE Churn = 0 AND ServiceCount <= 2) as service_upsell_opportunity,
    (SELECT COUNT(*) FROM customers 
     WHERE Churn = 0 AND Contract = 'Month-to-month') as contract_conversion_opportunity;


-- ==================================================
-- QUERY THE DASHBOARD
-- ==================================================

-- Executive Summary
SELECT * FROM v_executive_dashboard;

-- Segment Performance
SELECT * FROM v_churn_by_segment ORDER BY churn_rate DESC;

-- Early Warning Indicators
SELECT * FROM v_service_decline_risk
UNION ALL
SELECT * FROM v_payment_risk
UNION ALL
SELECT * FROM v_tenure_risk;
