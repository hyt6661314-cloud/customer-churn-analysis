"""
Visualization functions for customer churn analysis.
Creates charts and dashboards for data insights.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Optional, List, Tuple
import warnings
warnings.filterwarnings('ignore')

# Set style
sns.set_style('whitegrid')
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10


class ChurnVisualizer:
    """Visualization toolkit for churn analysis."""
    
    def __init__(self, df: pd.DataFrame):
        """
        Initialize visualizer with data.
        
        Args:
            df: DataFrame with customer data
        """
        self.df = df.copy()
        self.colors = sns.color_palette("husl", 8)
        
    def plot_churn_distribution(self, save_path: Optional[str] = None):
        """Plot overall churn distribution."""
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        # Count plot
        churn_counts = self.df['Churn'].value_counts()
        axes[0].bar(['Retained', 'Churned'], churn_counts.values, 
                   color=['#2ecc71', '#e74c3c'])
        axes[0].set_title('Customer Distribution', fontsize=14, fontweight='bold')
        axes[0].set_ylabel('Number of Customers')
        for i, v in enumerate(churn_counts.values):
            axes[0].text(i, v + 50, str(v), ha='center', fontweight='bold')
        
        # Percentage plot
        churn_pct = self.df['Churn'].value_counts(normalize=True) * 100
        axes[1].pie(churn_pct.values, labels=['Retained', 'Churned'], 
                   autopct='%1.1f%%', colors=['#2ecc71', '#e74c3c'],
                   startangle=90)
        axes[1].set_title('Churn Rate', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
    def plot_churn_by_category(self, category: str, 
                               save_path: Optional[str] = None):
        """
        Plot churn rate by categorical variable.
        
        Args:
            category: Column name to analyze
            save_path: Path to save figure
        """
        churn_by_cat = self.df.groupby(category)['Churn'].agg(['mean', 'count'])
        churn_by_cat = churn_by_cat.sort_values('mean', ascending=False)
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        bars = ax.bar(range(len(churn_by_cat)), churn_by_cat['mean'] * 100,
                     color=self.colors[:len(churn_by_cat)])
        ax.set_xlabel(category, fontsize=12)
        ax.set_ylabel('Churn Rate (%)', fontsize=12)
        ax.set_title(f'Churn Rate by {category}', fontsize=14, fontweight='bold')
        ax.set_xticks(range(len(churn_by_cat)))
        ax.set_xticklabels(churn_by_cat.index, rotation=45, ha='right')
        
        # Add value labels
        for i, (bar, val) in enumerate(zip(bars, churn_by_cat['mean'])):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                   f'{val*100:.1f}%\n(n={churn_by_cat["count"].iloc[i]})',
                   ha='center', va='bottom', fontsize=9)
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
    def plot_numerical_distribution(self, column: str, 
                                   by_churn: bool = True,
                                   save_path: Optional[str] = None):
        """
        Plot distribution of numerical variable.
        
        Args:
            column: Column name to plot
            by_churn: Whether to split by churn status
            save_path: Path to save figure
        """
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        if by_churn:
            # Distribution by churn
            self.df[self.df['Churn'] == 0][column].hist(
                bins=30, alpha=0.7, label='Retained', 
                color='#2ecc71', ax=axes[0]
            )
            self.df[self.df['Churn'] == 1][column].hist(
                bins=30, alpha=0.7, label='Churned', 
                color='#e74c3c', ax=axes[0]
            )
            axes[0].set_xlabel(column)
            axes[0].set_ylabel('Frequency')
            axes[0].set_title(f'{column} Distribution by Churn Status', 
                            fontsize=12, fontweight='bold')
            axes[0].legend()
            
            # Box plot
            self.df.boxplot(column=column, by='Churn', ax=axes[1])
            axes[1].set_xlabel('Churn Status (0=Retained, 1=Churned)')
            axes[1].set_ylabel(column)
            axes[1].set_title(f'{column} by Churn Status', 
                            fontsize=12, fontweight='bold')
            plt.suptitle('')  # Remove default title
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
    def plot_correlation_heatmap(self, save_path: Optional[str] = None):
        """Plot correlation heatmap of numerical features."""
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        corr_matrix = self.df[numeric_cols].corr()
        
        fig, ax = plt.subplots(figsize=(12, 10))
        sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm',
                   center=0, square=True, linewidths=1, ax=ax,
                   cbar_kws={"shrink": 0.8})
        ax.set_title('Feature Correlation Heatmap', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
    def plot_churn_by_tenure(self, save_path: Optional[str] = None):
        """Plot churn rate by tenure groups."""
        tenure_bins = [0, 12, 24, 48, 72]
        tenure_labels = ['0-12m', '12-24m', '24-48m', '48m+']
        self.df['TenureGroup'] = pd.cut(self.df['tenure'], bins=tenure_bins, 
                                       labels=tenure_labels)
        
        churn_by_tenure = self.df.groupby('TenureGroup')['Churn'].agg(['mean', 'count'])
        
        fig, ax = plt.subplots(figsize=(10, 6))
        bars = ax.bar(range(len(churn_by_tenure)), churn_by_tenure['mean'] * 100,
                     color=self.colors[:len(churn_by_tenure)])
        ax.set_xlabel('Tenure Group', fontsize=12)
        ax.set_ylabel('Churn Rate (%)', fontsize=12)
        ax.set_title('Churn Rate by Tenure', fontsize=14, fontweight='bold')
        ax.set_xticks(range(len(churn_by_tenure)))
        ax.set_xticklabels(tenure_labels)
        
        # Add value labels
        for i, (bar, val) in enumerate(zip(bars, churn_by_tenure['mean'])):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                   f'{val*100:.1f}%\n(n={churn_by_tenure["count"].iloc[i]})',
                   ha='center', va='bottom')
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
    def plot_rfm_segments(self, save_path: Optional[str] = None):
        """Plot RFM segment analysis."""
        if 'RFM_Segment' not in self.df.columns:
            print("⚠ RFM_Segment column not found. Run segment_customers_rfm() first.")
            return
        
        segment_analysis = self.df.groupby('RFM_Segment').agg({
            'Churn': ['mean', 'count'],
            'MonthlyCharges': 'mean'
        }).round(2)
        
        fig, axes = plt.subplots(1, 3, figsize=(18, 5))
        
        # Segment sizes
        segment_counts = self.df['RFM_Segment'].value_counts()
        axes[0].bar(range(len(segment_counts)), segment_counts.values,
                   color=self.colors[:len(segment_counts)])
        axes[0].set_title('Customer Segments', fontsize=12, fontweight='bold')
        axes[0].set_ylabel('Number of Customers')
        axes[0].set_xticks(range(len(segment_counts)))
        axes[0].set_xticklabels(segment_counts.index, rotation=45, ha='right')
        
        # Churn rate by segment
        churn_by_segment = self.df.groupby('RFM_Segment')['Churn'].mean()
        axes[1].bar(range(len(churn_by_segment)), churn_by_segment.values * 100,
                   color=self.colors[:len(churn_by_segment)])
        axes[1].set_title('Churn Rate by Segment', fontsize=12, fontweight='bold')
        axes[1].set_ylabel('Churn Rate (%)')
        axes[1].set_xticks(range(len(churn_by_segment)))
        axes[1].set_xticklabels(churn_by_segment.index, rotation=45, ha='right')
        
        # Revenue by segment
        revenue_by_segment = self.df.groupby('RFM_Segment')['MonthlyCharges'].mean()
        axes[2].bar(range(len(revenue_by_segment)), revenue_by_segment.values,
                   color=self.colors[:len(revenue_by_segment)])
        axes[2].set_title('Avg Monthly Revenue by Segment', 
                         fontsize=12, fontweight='bold')
        axes[2].set_ylabel('Monthly Charges ($)')
        axes[2].set_xticks(range(len(revenue_by_segment)))
        axes[2].set_xticklabels(revenue_by_segment.index, rotation=45, ha='right')
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
    def plot_service_adoption_impact(self, save_path: Optional[str] = None):
        """Plot impact of service adoption on churn."""
        service_churn = self.df.groupby('ServiceCount')['Churn'].agg(['mean', 'count'])
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Create bar chart
        bars = ax.bar(service_churn.index, service_churn['mean'] * 100,
                     color=self.colors[:len(service_churn)])
        ax.set_xlabel('Number of Services', fontsize=12)
        ax.set_ylabel('Churn Rate (%)', fontsize=12)
        ax.set_title('Impact of Service Bundling on Churn', 
                    fontsize=14, fontweight='bold')
        
        # Add trend line
        z = np.polyfit(service_churn.index, service_churn['mean'] * 100, 2)
        p = np.poly1d(z)
        ax.plot(service_churn.index, p(service_churn.index), 
               "r--", alpha=0.8, linewidth=2, label='Trend')
        ax.legend()
        
        # Add value labels
        for i, (bar, val) in enumerate(zip(bars, service_churn['mean'])):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 1,
                   f'{val*100:.1f}%',
                   ha='center', va='bottom')
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()
        
    def create_executive_dashboard(self, save_path: Optional[str] = None):
        """Create comprehensive executive dashboard."""
        fig = plt.figure(figsize=(16, 10))
        gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
        
        # 1. Overall Churn Rate
        ax1 = fig.add_subplot(gs[0, 0])
        churn_rate = self.df['Churn'].mean() * 100
        ax1.text(0.5, 0.5, f'{churn_rate:.1f}%', 
                ha='center', va='center', fontsize=48, fontweight='bold',
                color='#e74c3c')
        ax1.text(0.5, 0.2, 'Overall Churn Rate', 
                ha='center', va='center', fontsize=12)
        ax1.axis('off')
        
        # 2. Total Customers
        ax2 = fig.add_subplot(gs[0, 1])
        total_customers = len(self.df)
        ax2.text(0.5, 0.5, f'{total_customers:,}', 
                ha='center', va='center', fontsize=48, fontweight='bold',
                color='#3498db')
        ax2.text(0.5, 0.2, 'Total Customers', 
                ha='center', va='center', fontsize=12)
        ax2.axis('off')
        
        # 3. Revenue at Risk
        ax3 = fig.add_subplot(gs[0, 2])
        revenue_at_risk = self.df[self.df['Churn'] == 1]['MonthlyCharges'].sum()
        ax3.text(0.5, 0.5, f'${revenue_at_risk:,.0f}', 
                ha='center', va='center', fontsize=40, fontweight='bold',
                color='#e67e22')
        ax3.text(0.5, 0.2, 'Monthly Revenue Lost', 
                ha='center', va='center', fontsize=12)
        ax3.axis('off')
        
        # 4. Churn by Contract
        ax4 = fig.add_subplot(gs[1, :])
        contract_churn = self.df.groupby('Contract')['Churn'].mean() * 100
        ax4.bar(range(len(contract_churn)), contract_churn.values,
               color=self.colors[:len(contract_churn)])
        ax4.set_title('Churn Rate by Contract Type', fontweight='bold')
        ax4.set_ylabel('Churn Rate (%)')
        ax4.set_xticks(range(len(contract_churn)))
        ax4.set_xticklabels(contract_churn.index)
        for i, v in enumerate(contract_churn.values):
            ax4.text(i, v + 1, f'{v:.1f}%', ha='center')
        
        # 5. Churn by Tenure
        ax5 = fig.add_subplot(gs[2, :2])
        tenure_bins = [0, 12, 24, 48, 72]
        tenure_labels = ['0-12m', '12-24m', '24-48m', '48m+']
        self.df['TenureGroup'] = pd.cut(self.df['tenure'], 
                                       bins=tenure_bins, labels=tenure_labels)
        tenure_churn = self.df.groupby('TenureGroup')['Churn'].mean() * 100
        ax5.plot(range(len(tenure_churn)), tenure_churn.values, 
                marker='o', linewidth=2, markersize=10, color='#e74c3c')
        ax5.set_title('Churn Rate by Customer Tenure', fontweight='bold')
        ax5.set_ylabel('Churn Rate (%)')
        ax5.set_xticks(range(len(tenure_churn)))
        ax5.set_xticklabels(tenure_labels)
        ax5.grid(True, alpha=0.3)
        
        # 6. Service Adoption
        ax6 = fig.add_subplot(gs[2, 2])
        service_churn = self.df.groupby('ServiceCount')['Churn'].mean() * 100
        ax6.bar(service_churn.index, service_churn.values,
               color=self.colors[:len(service_churn)])
        ax6.set_title('Churn by Service Count', fontweight='bold')
        ax6.set_xlabel('# of Services')
        ax6.set_ylabel('Churn Rate (%)')
        
        fig.suptitle('Customer Churn Analysis Dashboard', 
                    fontsize=16, fontweight='bold', y=0.98)
        
        plt.tight_layout()
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.show()


def main():
    """Test visualization functions."""
    from data_loader import DataLoader
    
    loader = DataLoader()
    df = loader.load_from_db()
    
    viz = ChurnVisualizer(df)
    
    print("Creating visualizations...")
    viz.plot_churn_distribution()
    viz.plot_churn_by_category('Contract')
    viz.plot_numerical_distribution('MonthlyCharges')
    viz.create_executive_dashboard()


if __name__ == "__main__":
    main()
