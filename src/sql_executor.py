"""
SQL query executor for customer churn analysis.
Provides interface to execute SQL queries and retrieve results.
"""

import sqlite3
import pandas as pd
from pathlib import Path
from typing import Optional, List, Tuple


class SQLExecutor:
    """SQL query executor for churn analysis."""
    
    def __init__(self, db_path: str = "../data/churn.db"):
        """
        Initialize SQL executor.
        
        Args:
            db_path: Path to SQLite database
        """
        self.db_path = Path(db_path)
        if not self.db_path.exists():
            raise FileNotFoundError(f"Database not found: {db_path}")
    
    def execute_query(self, query: str) -> pd.DataFrame:
        """
        Execute SQL query and return results as DataFrame.
        
        Args:
            query: SQL query string
            
        Returns:
            DataFrame with query results
        """
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql(query, conn)
        conn.close()
        return df
    
    def execute_from_file(self, sql_file: str) -> pd.DataFrame:
        """
        Execute SQL query from file.
        
        Args:
            sql_file: Path to SQL file
            
        Returns:
            DataFrame with query results
        """
        with open(sql_file, 'r') as f:
            query = f.read()
        return self.execute_query(query)
    
    # ========== Pre-defined Analysis Queries ==========
    
    def get_churn_rate_by_contract(self) -> pd.DataFrame:
        """Get churn rate by contract type."""
        query = """
        SELECT 
            Contract,
            COUNT(*) as total_customers,
            SUM(Churn) as churned_customers,
            ROUND(AVG(Churn) * 100, 2) as churn_rate_pct
        FROM customers
        GROUP BY Contract
        ORDER BY churn_rate_pct DESC
        """
        return self.execute_query(query)
    
    def get_churn_rate_by_tenure_group(self) -> pd.DataFrame:
        """Get churn rate by tenure groups."""
        query = """
        SELECT 
            CASE 
                WHEN tenure <= 12 THEN '0-12 months'
                WHEN tenure <= 24 THEN '13-24 months'
                WHEN tenure <= 48 THEN '25-48 months'
                ELSE '48+ months'
            END as tenure_group,
            COUNT(*) as total_customers,
            SUM(Churn) as churned_customers,
            ROUND(AVG(Churn) * 100, 2) as churn_rate_pct
        FROM customers
        GROUP BY tenure_group
        ORDER BY 
            CASE tenure_group
                WHEN '0-12 months' THEN 1
                WHEN '13-24 months' THEN 2
                WHEN '25-48 months' THEN 3
                ELSE 4
            END
        """
        return self.execute_query(query)
    
    def get_high_risk_customers(self, risk_threshold: float = 0.5) -> pd.DataFrame:
        """
        Identify high-risk customers based on characteristics.
        
        Args:
            risk_threshold: Not used in SQL, but for filtering
            
        Returns:
            DataFrame with high-risk customers
        """
        query = """
        SELECT 
            customerID,
            tenure,
            Contract,
            MonthlyCharges,
            TotalCharges,
            ServiceCount,
            Churn
        FROM customers
        WHERE 
            tenure < 12 
            AND Contract = 'Month-to-month'
            AND ServiceCount <= 2
        ORDER BY MonthlyCharges DESC
        LIMIT 100
        """
        return self.execute_query(query)
    
    def get_revenue_impact_analysis(self) -> pd.DataFrame:
        """Calculate revenue impact of churn."""
        query = """
        SELECT 
            Churn,
            COUNT(*) as customer_count,
            ROUND(AVG(MonthlyCharges), 2) as avg_monthly_revenue,
            ROUND(SUM(MonthlyCharges), 2) as total_monthly_revenue,
            ROUND(AVG(TotalCharges), 2) as avg_lifetime_revenue,
            ROUND(SUM(TotalCharges), 2) as total_lifetime_revenue
        FROM customers
        GROUP BY Churn
        """
        return self.execute_query(query)
    
    def get_service_adoption_analysis(self) -> pd.DataFrame:
        """Analyze service adoption vs churn."""
        query = """
        SELECT 
            ServiceCount,
            COUNT(*) as total_customers,
            SUM(Churn) as churned_customers,
            ROUND(AVG(Churn) * 100, 2) as churn_rate_pct,
            ROUND(AVG(MonthlyCharges), 2) as avg_monthly_charges
        FROM customers
        GROUP BY ServiceCount
        ORDER BY ServiceCount
        """
        return self.execute_query(query)
    
    def get_cohort_retention(self) -> pd.DataFrame:
        """Get retention rates by tenure cohorts."""
        query = """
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
            ROUND(AVG(CASE WHEN Churn = 0 THEN 1 ELSE 0 END) * 100, 2) as retention_rate
        FROM customers
        GROUP BY cohort
        ORDER BY 
            CASE cohort
                WHEN '0-6m' THEN 1
                WHEN '6-12m' THEN 2
                WHEN '12-24m' THEN 3
                WHEN '24-36m' THEN 4
                ELSE 5
            END
        """
        return self.execute_query(query)
    
    def get_pricing_tier_analysis(self) -> pd.DataFrame:
        """Analyze churn by pricing tiers."""
        query = """
        SELECT 
            CASE 
                WHEN MonthlyCharges < 30 THEN 'Low ($0-30)'
                WHEN MonthlyCharges < 60 THEN 'Medium ($30-60)'
                WHEN MonthlyCharges < 90 THEN 'High ($60-90)'
                ELSE 'Premium ($90+)'
            END as price_tier,
            COUNT(*) as customers,
            ROUND(AVG(Churn) * 100, 2) as churn_rate_pct,
            ROUND(AVG(MonthlyCharges), 2) as avg_monthly_charges
        FROM customers
        GROUP BY price_tier
        ORDER BY 
            CASE price_tier
                WHEN 'Low ($0-30)' THEN 1
                WHEN 'Medium ($30-60)' THEN 2
                WHEN 'High ($60-90)' THEN 3
                ELSE 4
            END
        """
        return self.execute_query(query)
    
    def get_payment_method_analysis(self) -> pd.DataFrame:
        """Analyze churn by payment method."""
        query = """
        SELECT 
            PaymentMethod,
            COUNT(*) as total_customers,
            SUM(Churn) as churned_customers,
            ROUND(AVG(Churn) * 100, 2) as churn_rate_pct
        FROM customers
        GROUP BY PaymentMethod
        ORDER BY churn_rate_pct DESC
        """
        return self.execute_query(query)
    
    def get_multi_service_impact(self) -> pd.DataFrame:
        """Analyze impact of service bundling."""
        query = """
        SELECT 
            CASE 
                WHEN ServiceCount = 1 THEN 'Single Service'
                WHEN ServiceCount <= 3 THEN '2-3 Services'
                WHEN ServiceCount <= 5 THEN '4-5 Services'
                ELSE '6+ Services'
            END as service_bundle,
            COUNT(*) as customers,
            ROUND(AVG(Churn) * 100, 2) as churn_rate_pct,
            ROUND(AVG(MonthlyCharges), 2) as avg_revenue
        FROM customers
        GROUP BY service_bundle
        ORDER BY 
            CASE service_bundle
                WHEN 'Single Service' THEN 1
                WHEN '2-3 Services' THEN 2
                WHEN '4-5 Services' THEN 3
                ELSE 4
            END
        """
        return self.execute_query(query)


def main():
    """Test SQL executor functions."""
    executor = SQLExecutor()
    
    print("\n" + "="*60)
    print("CHURN RATE BY CONTRACT TYPE")
    print("="*60)
    print(executor.get_churn_rate_by_contract())
    
    print("\n" + "="*60)
    print("CHURN RATE BY TENURE GROUP")
    print("="*60)
    print(executor.get_churn_rate_by_tenure_group())
    
    print("\n" + "="*60)
    print("REVENUE IMPACT ANALYSIS")
    print("="*60)
    print(executor.get_revenue_impact_analysis())
    
    print("\n" + "="*60)
    print("SERVICE ADOPTION VS CHURN")
    print("="*60)
    print(executor.get_service_adoption_analysis())


if __name__ == "__main__":
    main()
