-- Analysis Queries for Customer Churn Project
-- Collection of SQL queries for business insights

-- ==================================================
-- 1. OVERALL METRICS
-- ==================================================

-- Overall churn rate and customer counts
SELECT 
    COUNT(*) as total_customers,
    SUM(Churn) as churned_customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate_pct,
    SUM(CASE WHEN Churn = 0 THEN 1 ELSE 0 END) as retained_customers
FROM customers;


-- ==================================================
-- 2. CHURN ANALYSIS BY CONTRACT TYPE
-- ==================================================

-- Churn rate by contract type
SELECT 
    Contract,
    COUNT(*) as total_customers,
    SUM(Churn) as churned_customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate_pct,
    ROUND(AVG(MonthlyCharges), 2) as avg_monthly_charges,
    ROUND(AVG(tenure), 1) as avg_tenure
FROM customers
GROUP BY Contract
ORDER BY churn_rate_pct DESC;


-- ==================================================
-- 3. TENURE ANALYSIS
-- ==================================================

-- Churn rate by tenure groups
SELECT 
    CASE 
        WHEN tenure <= 6 THEN '0-6 months'
        WHEN tenure <= 12 THEN '6-12 months'
        WHEN tenure <= 24 THEN '12-24 months'
        WHEN tenure <= 48 THEN '24-48 months'
        ELSE '48+ months'
    END as tenure_group,
    COUNT(*) as total_customers,
    SUM(Churn) as churned_customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate_pct
FROM customers
GROUP BY tenure_group
ORDER BY 
    CASE tenure_group
        WHEN '0-6 months' THEN 1
        WHEN '6-12 months' THEN 2
        WHEN '12-24 months' THEN 3
        WHEN '24-48 months' THEN 4
        ELSE 5
    END;


-- ==================================================
-- 4. HIGH-RISK CUSTOMER IDENTIFICATION
-- ==================================================

-- Identify high-risk customers (short tenure + month-to-month + few services)
SELECT 
    customerID,
    tenure,
    Contract,
    ServiceCount,
    MonthlyCharges,
    TotalCharges,
    Churn
FROM customers
WHERE 
    tenure < 12 
    AND Contract = 'Month-to-month'
    AND ServiceCount <= 2
ORDER BY MonthlyCharges DESC
LIMIT 100;


-- ==================================================
-- 5. REVENUE IMPACT ANALYSIS
-- ==================================================

-- Revenue impact of churn
SELECT 
    Churn,
    CASE WHEN Churn = 1 THEN 'Churned' ELSE 'Retained' END as status,
    COUNT(*) as customer_count,
    ROUND(AVG(MonthlyCharges), 2) as avg_monthly_revenue,
    ROUND(SUM(MonthlyCharges), 2) as total_monthly_revenue,
    ROUND(AVG(TotalCharges), 2) as avg_lifetime_revenue,
    ROUND(SUM(TotalCharges), 2) as total_lifetime_revenue
FROM customers
GROUP BY Churn;

-- Monthly revenue at risk
SELECT 
    ROUND(SUM(CASE WHEN Churn = 1 THEN MonthlyCharges ELSE 0 END), 2) as monthly_revenue_lost,
    ROUND(SUM(CASE WHEN Churn = 0 THEN MonthlyCharges ELSE 0 END), 2) as monthly_revenue_retained,
    ROUND(SUM(CASE WHEN Churn = 1 THEN MonthlyCharges ELSE 0 END) / 
          SUM(MonthlyCharges) * 100, 2) as pct_revenue_at_risk
FROM customers;


-- ==================================================
-- 6. SERVICE ADOPTION ANALYSIS
-- ==================================================

-- Service bundling impact on churn
SELECT 
    ServiceCount,
    COUNT(*) as total_customers,
    SUM(Churn) as churned_customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate_pct,
    ROUND(AVG(MonthlyCharges), 2) as avg_monthly_charges,
    ROUND(AVG(tenure), 1) as avg_tenure
FROM customers
GROUP BY ServiceCount
ORDER BY ServiceCount;

-- Single service vs. multiple services comparison
SELECT 
    CASE 
        WHEN ServiceCount = 1 THEN 'Single Service'
        ELSE 'Multiple Services'
    END as service_group,
    COUNT(*) as customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate_pct,
    ROUND(AVG(MonthlyCharges), 2) as avg_revenue
FROM customers
GROUP BY service_group;


-- ==================================================
-- 7. PRICING TIER ANALYSIS
-- ==================================================

-- Churn by pricing tiers
SELECT 
    CASE 
        WHEN MonthlyCharges < 30 THEN 'Tier 1: $0-30'
        WHEN MonthlyCharges < 60 THEN 'Tier 2: $30-60'
        WHEN MonthlyCharges < 90 THEN 'Tier 3: $60-90'
        ELSE 'Tier 4: $90+'
    END as price_tier,
    COUNT(*) as customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate_pct,
    ROUND(AVG(MonthlyCharges), 2) as avg_monthly_charges
FROM customers
GROUP BY price_tier
ORDER BY 
    CASE price_tier
        WHEN 'Tier 1: $0-30' THEN 1
        WHEN 'Tier 2: $30-60' THEN 2
        WHEN 'Tier 3: $60-90' THEN 3
        ELSE 4
    END;


-- ==================================================
-- 8. PAYMENT METHOD ANALYSIS
-- ==================================================

-- Churn rate by payment method
SELECT 
    PaymentMethod,
    COUNT(*) as total_customers,
    SUM(Churn) as churned_customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate_pct
FROM customers
GROUP BY PaymentMethod
ORDER BY churn_rate_pct DESC;


-- ==================================================
-- 9. CUSTOMER SEGMENTATION
-- ==================================================

-- Segment customers by value and risk
SELECT 
    CASE 
        WHEN tenure > 24 AND ServiceCount >= 4 THEN 'Champions'
        WHEN tenure > 12 AND ServiceCount >= 3 THEN 'Loyal Customers'
        WHEN tenure <= 12 AND ServiceCount >= 3 THEN 'Potential Loyalists'
        WHEN tenure <= 12 AND ServiceCount <= 2 THEN 'At Risk'
        ELSE 'Needs Attention'
    END as segment,
    COUNT(*) as customers,
    ROUND(AVG(Churn) * 100, 2) as churn_rate_pct,
    ROUND(AVG(MonthlyCharges), 2) as avg_revenue,
    ROUND(SUM(MonthlyCharges), 2) as total_revenue
FROM customers
GROUP BY segment
ORDER BY total_revenue DESC;


-- ==================================================
-- 10. RETENTION COHORT ANALYSIS
-- ==================================================

-- Retention rates by cohort
SELECT 
    CASE 
        WHEN tenure <= 6 THEN '0-6m'
        WHEN tenure <= 12 THEN '6-12m'
        WHEN tenure <= 24 THEN '12-24m'
        WHEN tenure <= 36 THEN '24-36m'
        ELSE '36m+'
    END as cohort,
    COUNT(*) as customers,
    SUM(CASE WHEN Churn = 0 THEN 1 ELSE 0 END) as retained,
    SUM(CASE WHEN Churn = 1 THEN 1 ELSE 0 END) as churned,
    ROUND(AVG(CASE WHEN Churn = 0 THEN 1 ELSE 0 END) * 100, 2) as retention_rate,
    ROUND(AVG(MonthlyCharges), 2) as avg_revenue
FROM customers
GROUP BY cohort
ORDER BY 
    CASE cohort
        WHEN '0-6m' THEN 1
        WHEN '6-12m' THEN 2
        WHEN '12-24m' THEN 3
        WHEN '24-36m' THEN 4
        ELSE 5
    END;


-- ==================================================
-- 11. TOP OPPORTUNITIES
-- ==================================================

-- Opportunity 1: Convert month-to-month to annual contracts
SELECT 
    'Contract Conversion Opportunity' as opportunity,
    COUNT(*) as affected_customers,
    ROUND(AVG(Churn) * 100, 2) as current_churn_rate,
    ROUND(SUM(MonthlyCharges), 2) as monthly_revenue_at_risk
FROM customers
WHERE Contract = 'Month-to-month' AND Churn = 0;

-- Opportunity 2: Service bundling for single-service customers
SELECT 
    'Service Bundling Opportunity' as opportunity,
    COUNT(*) as affected_customers,
    ROUND(AVG(Churn) * 100, 2) as current_churn_rate,
    ROUND(SUM(MonthlyCharges), 2) as monthly_revenue_potential
FROM customers
WHERE ServiceCount <= 2 AND Churn = 0;

-- Opportunity 3: Early intervention for new customers
SELECT 
    'New Customer Retention Program' as opportunity,
    COUNT(*) as affected_customers,
    ROUND(AVG(Churn) * 100, 2) as current_churn_rate,
    ROUND(SUM(MonthlyCharges), 2) as monthly_revenue_at_risk
FROM customers
WHERE tenure <= 3 AND Churn = 0;
