import pandas as pd
import sqlalchemy
import os
import sys
import logging
import matplotlib.pyplot as plt
from sqlalchemy import create_engine

# Add root directory to sys.path for importing config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.db_config import DB_CONFIG

# Configuration
PROCESSED_DIR = os.path.join('data', 'processed')
LOG_PATH = os.path.join('logs', 'app.log')

# Setup Logging
os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_PATH),
        logging.StreamHandler()
    ]
)

def run_analysis():
    logging.info("Starting Python-based Data Analysis...")
    
    engine = None
    try:
        # 1. Create SQLAlchemy Engine using pymysql
        # Format: mysql+pymysql://user:password@host/database
        connection_url = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}/{DB_CONFIG['database']}"
        engine = create_engine(connection_url)
        logging.info("SQLAlchemy engine created successfully for analysis.")
        
        # 2. Fetch data using pandas with SQLAlchemy engine
        query = "SELECT * FROM orders"
        df = pd.read_sql(query, engine)
        logging.info(f"Successfully fetched {len(df)} rows from MySQL.")
        
        df['order_date'] = pd.to_datetime(df['order_date'])
        
        # 3. Top Product Analysis
        top_products = df.groupby('product_id')['revenue'].sum().sort_values(ascending=False).head(10)
        top_products.to_csv(os.path.join(PROCESSED_DIR, 'top_products.csv'))
        logging.info("Top 10 products saved to data/processed/top_products.csv")
        
        # 4. Revenue Trend Analysis (Monthly)
        df['order_month'] = df['order_date'].dt.to_period('M')
        monthly_revenue = df.groupby('order_month')['revenue'].sum()
        monthly_revenue.to_csv(os.path.join(PROCESSED_DIR, 'monthly_revenue.csv'))
        logging.info("Monthly revenue trends saved to data/processed/monthly_revenue.csv")
        
        # 5. Generate Visualization
        plt.figure(figsize=(10, 6))
        monthly_revenue.plot(kind='line', marker='o', color='teal', linewidth=2)
        plt.title('Monthly Revenue Trend (2022-2025)')
        plt.xlabel('Month')
        plt.ylabel('Revenue ($)')
        plt.grid(True, linestyle='--', alpha=0.7)
        
        chart_path = os.path.join(PROCESSED_DIR, 'revenue_trends.png')
        plt.savefig(chart_path)
        logging.info(f"Analysis chart saved to {chart_path}")
        
        logging.info("Analysis completed successfully.")
            
    except Exception as e:
        logging.error(f"Error during data analysis: {e}")
    finally:
        if engine:
            engine.dispose()
            logging.info("SQLAlchemy engine disposed.")

if __name__ == "__main__":
    run_analysis()
