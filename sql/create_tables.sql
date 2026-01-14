-- Create Customers Table
-- E-commerce Platform Customer Churn Analysis

CREATE TABLE IF NOT EXISTS customers (
    customerID TEXT PRIMARY KEY,
    gender INTEGER,
    SeniorCitizen INTEGER,
    Partner INTEGER,
    Dependents INTEGER,
    tenure INTEGER,
    PhoneService INTEGER,
    MultipleLines TEXT,
    InternetService TEXT,
    OnlineSecurity TEXT,
    OnlineBackup TEXT,
    DeviceProtection TEXT,
    TechSupport TEXT,
    StreamingTV TEXT,
    StreamingMovies TEXT,
    Contract TEXT,
    PaperlessBilling INTEGER,
    PaymentMethod TEXT,
    MonthlyCharges REAL,
    TotalCharges REAL,
    Churn INTEGER,
    MonthlyChargesPerService REAL,
    ServiceCount INTEGER
);

-- Create indices for common queries
CREATE INDEX IF NOT EXISTS idx_churn ON customers(Churn);
CREATE INDEX IF NOT EXISTS idx_tenure ON customers(tenure);
CREATE INDEX IF NOT EXISTS idx_contract ON customers(Contract);
CREATE INDEX IF NOT EXISTS idx_monthly_charges ON customers(MonthlyCharges);
CREATE INDEX IF NOT EXISTS idx_service_count ON customers(ServiceCount);
