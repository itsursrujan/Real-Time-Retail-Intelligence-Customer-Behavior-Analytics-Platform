import pandas as pd
import numpy as np
import os
import logging
from datetime import datetime, timedelta

# Configuration
RAW_DATA_PATH = os.path.join('data', 'raw', 'orders.csv')
NUM_RECORDS = 10000
NUM_CUSTOMERS = 1000
NUM_PRODUCTS = 200

# Setup Logging
os.makedirs('logs', exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join('logs', 'app.log')),
        logging.StreamHandler()
    ]
)

def generate_data():
    logging.info(f"Starting data generation for {NUM_RECORDS} records...")
    
    # Generate unique order IDs
    order_ids = range(1, NUM_RECORDS + 1)
    
    # Generate customer IDs (1-1000)
    customer_ids = np.random.randint(1, NUM_CUSTOMERS + 1, size=NUM_RECORDS)
    
    # Generate product IDs (1-200)
    product_ids = np.random.randint(1, NUM_PRODUCTS + 1, size=NUM_RECORDS)
    
    # Generate quantities (1-5, skewed toward 1-2)
    # Using a poisson distribution for skewed quantity
    quantities = np.clip(np.random.poisson(lam=1.2, size=NUM_RECORDS) + 1, 1, 5)
    
    # Generate realistic prices (10.0 to 500.0)
    prices = np.round(np.random.gamma(shape=2, scale=50, size=NUM_RECORDS) + 10, 2)
    
    # Generate random dates (2022-2025)
    start_date = datetime(2022, 1, 1)
    end_date = datetime(2025, 12, 31)
    time_delta = end_date - start_date
    random_days = np.random.randint(0, time_delta.days, size=NUM_RECORDS)
    order_dates = [start_date + timedelta(days=int(d)) for d in random_days]
    
    # Create DataFrame
    df = pd.DataFrame({
        'order_id': order_ids,
        'customer_id': customer_ids,
        'product_id': product_ids,
        'quantity': quantities,
        'price': prices,
        'order_date': order_dates
    })
    
    # Ensure no nulls
    assert df.isnull().sum().sum() == 0, "Null values found in generated data"
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(RAW_DATA_PATH), exist_ok=True)
    
    # Save to CSV
    df.to_csv(RAW_DATA_PATH, index=False)
    logging.info(f"Successfully generated and saved data to {RAW_DATA_PATH}")

if __name__ == "__main__":
    generate_data()
