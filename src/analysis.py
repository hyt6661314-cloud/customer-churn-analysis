"""
Analysis functions for customer churn project.
Statistical analysis, segmentation, and business insights.
"""

import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, List, Tuple, Optional
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans


class ChurnAnalyzer:
    """Customer churn analysis toolkit."""
    
    def __init__(self, df: pd.DataFrame):
        """
        Initialize analyzer with data.
        
        Args:
            df: DataFrame with customer data
        """
        self.df = df.copy()
        
    def detect_anomalies_iqr(self, column: str, 
                            threshold: float = 1.5) -> pd.DataFrame:
        """
        Detect anomalies using IQR method.
        
        Args:
            column: Column name to analyze
            threshold: IQR multiplier (default 1.5)
            
        Returns:
            DataFrame with anomaly flags
        """
        Q1 = self.df[column].quantile(0.25)
        Q3 = self.df[column].quantile(0.75)
        IQR = Q3 - Q1
        
        lower_bound = Q1 - threshold * IQR
        upper_bound = Q3 + threshold * IQR
        
        self.df[f'{column}_anomaly'] = (
            (self.df[column] < lower_bound) | 
            (self.df[column] > upper_bound)
        )
        
        n_anomalies = self.df[f'{column}_anomaly'].sum()
        print(f"✓ Detected {n_anomalies} anomalies in {column}")
        print(f"  Range: [{lower_bound:.2f}, {upper_bound:.2f}]")
        
        return self.df
    
    def detect_anomalies_zscore(self, column: str, 
                               threshold: float = 3.0) -> pd.DataFrame:
        """
        Detect anomalies using Z-score method.
        
        Args:
            column: Column name to analyze
            threshold: Z-score threshold
            
        Returns:
            DataFrame with anomaly flags
        """
        z_scores = np.abs(stats.zscore(self.df[column].dropna()))
        self.df[f'{column}_zscore_anomaly'] = False
        self.df.loc[self.df[column].notna(), f'{column}_zscore_anomaly'] = \
            z_scores > threshold
        
        n_anomalies = self.df[f'{column}_zscore_anomaly'].sum()
        print(f"✓ Detected {n_anomalies} anomalies in {column} (Z-score)")
        
        return self.df
    
    def segment_customers_rfm(self) -> pd.DataFrame:
        """
        Segment customers using RFM-like approach.
        R = Recency (tenure), F = Frequency (services), M = Monetary (charges)
        
        Returns:
            DataFrame with RFM segments
        """
        # Calculate RFM scores (1-5, higher is better)
        self.df['R_Score'] = pd.qcut(
            self.df['tenure'], 
            q=5, 
            labels=[1, 2, 3, 4, 5], 
            duplicates='drop'
        )
        
        self.df['F_Score'] = pd.qcut(
            self.df['ServiceCount'], 
            q=5, 
            labels=[1, 2, 3, 4, 5], 
            duplicates='drop'
        )
        
        self.df['M_Score'] = pd.qcut(
            self.df['MonthlyCharges'], 
            q=5, 
            labels=[1, 2, 3, 4, 5], 
            duplicates='drop'
        )
        
        # Convert to numeric
        self.df['R_Score'] = self.df['R_Score'].astype(int)
        self.df['F_Score'] = self.df['F_Score'].astype(int)
        self.df['M_Score'] = self.df['M_Score'].astype(int)
        
        # Calculate RFM score
        self.df['RFM_Score'] = (
            self.df['R_Score'] + 
            self.df['F_Score'] + 
            self.df['M_Score']
        )
        
        # Segment based on RFM score
        def rfm_segment(score):
            if score >= 12:
                return 'Champions'
            elif score >= 9:
                return 'Loyal'
            elif score >= 6:
                return 'Potential'
            else:
                return 'At Risk'
        
        self.df['RFM_Segment'] = self.df['RFM_Score'].apply(rfm_segment)
        
        print("\n✓ RFM Segmentation Complete")
        print(self.df['RFM_Segment'].value_counts())
        
        return self.df
    
    def segment_by_behavior(self, n_clusters: int = 4) -> pd.DataFrame:
        """
        Segment customers using K-Means clustering.
        
        Args:
            n_clusters: Number of clusters
            
        Returns:
            DataFrame with cluster assignments
        """
        # Select features for clustering
        feature_cols = ['tenure', 'MonthlyCharges', 'TotalCharges', 
                       'ServiceCount']
        X = self.df[feature_cols].copy()
        
        # Handle missing values
        X = X.fillna(X.mean())
        
        # Standardize features
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # K-Means clustering
        kmeans = KMeans(n_clusters=n_clusters, random_state=42)
        self.df['Cluster'] = kmeans.fit_predict(X_scaled)
        
        print(f"\n✓ Behavior-based Segmentation ({n_clusters} clusters)")
        print(self.df['Cluster'].value_counts().sort_index())
        
        return self.df
    
    def calculate_churn_drivers(self, target: str = 'Churn') -> pd.DataFrame:
        """
        Calculate correlation of features with churn.
        
        Args:
            target: Target column name
            
        Returns:
            DataFrame with correlations
        """
        # Select numeric columns
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        numeric_cols = [col for col in numeric_cols if col != target]
        
        # Calculate correlations
        correlations = []
        for col in numeric_cols:
            corr = self.df[col].corr(self.df[target])
            correlations.append({
                'Feature': col,
                'Correlation': corr,
                'Abs_Correlation': abs(corr)
            })
        
        corr_df = pd.DataFrame(correlations)
        corr_df = corr_df.sort_values('Abs_Correlation', ascending=False)
        
        print("\n✓ Top Churn Drivers (by correlation):")
        print(corr_df.head(10))
        
        return corr_df
    
    def analyze_high_churn_segments(self, 
                                   threshold: float = 0.4) -> pd.DataFrame:
        """
        Identify segments with high churn rates.
        
        Args:
            threshold: Churn rate threshold
            
        Returns:
            DataFrame with high churn segments
        """
        segments = []
        
        # Analyze by contract type
        contract_churn = self.df.groupby('Contract')['Churn'].agg(['mean', 'count'])
        for contract, row in contract_churn.iterrows():
            if row['mean'] > threshold:
                segments.append({
                    'Segment': f'Contract: {contract}',
                    'Churn_Rate': row['mean'],
                    'Count': row['count']
                })
        
        # Analyze by tenure groups
        self.df['TenureGroup'] = pd.cut(
            self.df['tenure'], 
            bins=[0, 12, 24, 48, 100],
            labels=['0-12m', '12-24m', '24-48m', '48m+']
        )
        tenure_churn = self.df.groupby('TenureGroup')['Churn'].agg(['mean', 'count'])
        for tenure, row in tenure_churn.iterrows():
            if row['mean'] > threshold:
                segments.append({
                    'Segment': f'Tenure: {tenure}',
                    'Churn_Rate': row['mean'],
                    'Count': row['count']
                })
        
        # Analyze by monthly charges
        self.df['ChargeGroup'] = pd.cut(
            self.df['MonthlyCharges'],
            bins=[0, 30, 60, 90, 150],
            labels=['$0-30', '$30-60', '$60-90', '$90+']
        )
        charge_churn = self.df.groupby('ChargeGroup')['Churn'].agg(['mean', 'count'])
        for charge, row in charge_churn.iterrows():
            if row['mean'] > threshold:
                segments.append({
                    'Segment': f'Monthly Charges: {charge}',
                    'Churn_Rate': row['mean'],
                    'Count': row['count']
                })
        
        segments_df = pd.DataFrame(segments)
        segments_df = segments_df.sort_values('Churn_Rate', ascending=False)
        
        print(f"\n✓ High Churn Segments (>{threshold*100}% churn rate):")
        print(segments_df)
        
        return segments_df
    
    def calculate_customer_lifetime_value(self) -> pd.DataFrame:
        """
        Calculate Customer Lifetime Value (CLV).
        
        Returns:
            DataFrame with CLV calculations
        """
        # Simple CLV = Monthly Charges * Expected Tenure
        # Expected Tenure = Average tenure for non-churned customers
        avg_tenure_retained = self.df[self.df['Churn'] == 0]['tenure'].mean()
        
        self.df['Expected_Tenure'] = np.where(
            self.df['Churn'] == 1,
            self.df['tenure'],
            avg_tenure_retained
        )
        
        self.df['CLV'] = self.df['MonthlyCharges'] * self.df['Expected_Tenure']
        
        print("\n✓ Customer Lifetime Value Calculated")
        print(f"  Average CLV: ${self.df['CLV'].mean():.2f}")
        print(f"  Median CLV: ${self.df['CLV'].median():.2f}")
        print(f"  Total CLV: ${self.df['CLV'].sum():,.2f}")
        
        return self.df
    
    def identify_retention_opportunities(self) -> Dict:
        """
        Identify key retention opportunities based on data insights.
        
        Returns:
            Dictionary with opportunity insights
        """
        opportunities = {}
        
        # Opportunity 1: Service bundling
        single_service_churn = self.df[self.df['ServiceCount'] == 1]['Churn'].mean()
        multi_service_churn = self.df[self.df['ServiceCount'] > 3]['Churn'].mean()
        opportunities['service_bundling'] = {
            'single_service_churn': single_service_churn,
            'multi_service_churn': multi_service_churn,
            'potential_improvement': single_service_churn - multi_service_churn,
            'affected_customers': len(self.df[self.df['ServiceCount'] == 1])
        }
        
        # Opportunity 2: Contract conversion
        monthly_churn = self.df[self.df['Contract'] == 'Month-to-month']['Churn'].mean()
        annual_churn = self.df[self.df['Contract'].isin(['One year', 'Two year'])]['Churn'].mean()
        opportunities['contract_conversion'] = {
            'monthly_churn': monthly_churn,
            'annual_churn': annual_churn,
            'potential_improvement': monthly_churn - annual_churn,
            'affected_customers': len(self.df[self.df['Contract'] == 'Month-to-month'])
        }
        
        # Opportunity 3: Early intervention (first 3 months)
        early_churn = self.df[self.df['tenure'] <= 3]['Churn'].mean()
        overall_churn = self.df['Churn'].mean()
        opportunities['early_intervention'] = {
            'early_churn_rate': early_churn,
            'overall_churn_rate': overall_churn,
            'risk_multiplier': early_churn / overall_churn,
            'affected_customers': len(self.df[self.df['tenure'] <= 3])
        }
        
        print("\n✓ Retention Opportunities Identified:")
        for opp, metrics in opportunities.items():
            print(f"\n  {opp.upper()}:")
            for key, value in metrics.items():
                if isinstance(value, float):
                    print(f"    {key}: {value:.2%}" if value < 1 else f"    {key}: {value:.2f}")
                else:
                    print(f"    {key}: {value:,}")
        
        return opportunities


def main():
    """Test analysis functions."""
    from data_loader import DataLoader
    
    loader = DataLoader()
    df = loader.load_from_db()
    
    analyzer = ChurnAnalyzer(df)
    
    print("\n" + "="*60)
    print("ANOMALY DETECTION")
    print("="*60)
    analyzer.detect_anomalies_iqr('MonthlyCharges')
    
    print("\n" + "="*60)
    print("RFM SEGMENTATION")
    print("="*60)
    analyzer.segment_customers_rfm()
    
    print("\n" + "="*60)
    print("CHURN DRIVERS")
    print("="*60)
    analyzer.calculate_churn_drivers()
    
    print("\n" + "="*60)
    print("HIGH CHURN SEGMENTS")
    print("="*60)
    analyzer.analyze_high_churn_segments()
    
    print("\n" + "="*60)
    print("RETENTION OPPORTUNITIES")
    print("="*60)
    analyzer.identify_retention_opportunities()


if __name__ == "__main__":
    main()
