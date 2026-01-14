"""
Data loading and preprocessing module.
Handles CSV loading, SQLite database creation, and data cleaning.
"""

import pandas as pd
import numpy as np
import sqlite3
from pathlib import Path
from typing import Tuple, Optional


class DataLoader:
    """Data loader for customer churn analysis."""
    
    def __init__(self, data_dir: str = "../data"):
        """
        Initialize data loader.
        
        Args:
            data_dir: Path to data directory
        """
        self.data_dir = Path(data_dir)
        self.raw_dir = self.data_dir / "raw"
        self.processed_dir = self.data_dir / "processed"
        self.db_path = self.data_dir / "churn.db"
        
    def load_raw_data(self, filename: str = "Telco-Customer-Churn.csv") -> pd.DataFrame:
        """
        Load raw CSV data.
        
        Args:
            filename: Name of CSV file
            
        Returns:
            DataFrame with raw data
        """
        filepath = self.raw_dir / filename
        df = pd.read_csv(filepath)
        print(f"✓ Loaded {len(df)} records from {filename}")
        return df
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and preprocess data.
        
        Args:
            df: Raw DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        df_clean = df.copy()
        
        # Convert TotalCharges to numeric (handle spaces)
        df_clean['TotalCharges'] = pd.to_numeric(
            df_clean['TotalCharges'], 
            errors='coerce'
        )
        
        # Fill missing TotalCharges with 0 (new customers)
        df_clean['TotalCharges'].fillna(0, inplace=True)
        
        # Convert binary columns to 0/1
        binary_cols = ['Churn', 'Partner', 'Dependents', 'PhoneService', 
                      'PaperlessBilling']
        for col in binary_cols:
            if col in df_clean.columns:
                df_clean[col] = (df_clean[col] == 'Yes').astype(int)
        
        # Convert gender to binary
        if 'gender' in df_clean.columns:
            df_clean['gender'] = (df_clean['gender'] == 'Male').astype(int)
        
        # Create additional features
        df_clean['MonthlyChargesPerService'] = df_clean['MonthlyCharges'] / (
            df_clean['tenure'] + 1
        )
        
        # Service count
        service_cols = ['PhoneService', 'InternetService', 
                       'OnlineSecurity', 'OnlineBackup',
                       'DeviceProtection', 'TechSupport', 
                       'StreamingTV', 'StreamingMovies']
        
        df_clean['ServiceCount'] = 0
        for col in service_cols:
            if col in df_clean.columns:
                if df_clean[col].dtype == 'object':
                    df_clean['ServiceCount'] += (df_clean[col] != 'No').astype(int)
                else:
                    df_clean['ServiceCount'] += df_clean[col]
        
        print(f"✓ Data cleaned: {len(df_clean)} records, {len(df_clean.columns)} columns")
        print(f"  Missing values: {df_clean.isnull().sum().sum()}")
        
        return df_clean
    
    def save_processed_data(self, df: pd.DataFrame, 
                           filename: str = "processed_data.csv"):
        """
        Save processed data to CSV.
        
        Args:
            df: Processed DataFrame
            filename: Output filename
        """
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        filepath = self.processed_dir / filename
        df.to_csv(filepath, index=False)
        print(f"✓ Saved processed data to {filepath}")
    
    def create_sqlite_db(self, df: pd.DataFrame, 
                        table_name: str = "customers") -> str:
        """
        Create SQLite database from DataFrame.
        
        Args:
            df: DataFrame to save
            table_name: Name of table
            
        Returns:
            Path to database file
        """
        # Create connection
        conn = sqlite3.connect(self.db_path)
        
        # Write DataFrame to SQL
        df.to_sql(table_name, conn, if_exists='replace', index=False)
        
        # Create indices for common queries
        cursor = conn.cursor()
        cursor.execute(f"CREATE INDEX IF NOT EXISTS idx_churn ON {table_name}(Churn)")
        cursor.execute(f"CREATE INDEX IF NOT EXISTS idx_tenure ON {table_name}(tenure)")
        cursor.execute(f"CREATE INDEX IF NOT EXISTS idx_contract ON {table_name}(Contract)")
        
        conn.commit()
        conn.close()
        
        print(f"✓ Created SQLite database at {self.db_path}")
        print(f"  Table: {table_name}, Records: {len(df)}")
        
        return str(self.db_path)
    
    def load_from_db(self, table_name: str = "customers") -> pd.DataFrame:
        """
        Load data from SQLite database.
        
        Args:
            table_name: Name of table
            
        Returns:
            DataFrame with data
        """
        conn = sqlite3.connect(self.db_path)
        df = pd.read_sql(f"SELECT * FROM {table_name}", conn)
        conn.close()
        print(f"✓ Loaded {len(df)} records from database")
        return df
    
    def get_data_summary(self, df: pd.DataFrame) -> dict:
        """
        Get data summary statistics.
        
        Args:
            df: DataFrame
            
        Returns:
            Dictionary with summary statistics
        """
        summary = {
            'total_customers': len(df),
            'churn_count': df['Churn'].sum() if 'Churn' in df.columns else 0,
            'churn_rate': df['Churn'].mean() if 'Churn' in df.columns else 0,
            'numeric_columns': len(df.select_dtypes(include=[np.number]).columns),
            'categorical_columns': len(df.select_dtypes(include=['object']).columns),
            'missing_values': df.isnull().sum().sum()
        }
        return summary


def main():
    """Main function for testing data loader."""
    loader = DataLoader()
    
    # Load raw data
    print("\n" + "="*50)
    print("LOADING RAW DATA")
    print("="*50)
    df = loader.load_raw_data()
    
    # Clean data
    print("\n" + "="*50)
    print("CLEANING DATA")
    print("="*50)
    df_clean = loader.clean_data(df)
    
    # Save processed data
    print("\n" + "="*50)
    print("SAVING PROCESSED DATA")
    print("="*50)
    loader.save_processed_data(df_clean)
    
    # Create SQLite database
    print("\n" + "="*50)
    print("CREATING SQLITE DATABASE")
    print("="*50)
    loader.create_sqlite_db(df_clean)
    
    # Get summary
    print("\n" + "="*50)
    print("DATA SUMMARY")
    print("="*50)
    summary = loader.get_data_summary(df_clean)
    for key, value in summary.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    main()
