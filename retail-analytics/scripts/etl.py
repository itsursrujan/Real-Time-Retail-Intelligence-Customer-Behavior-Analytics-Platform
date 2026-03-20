import pandas as pd
import os
import logging

# Configuration
RAW_DATA_PATH = os.path.join('data', 'raw', 'orders.csv')
PROCESSED_DATA_PATH = os.path.join('data', 'processed', 'orders_cleaned.csv')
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

def etl_process():
    logging.info("Starting ETL process...")
    
    # Check if raw data exists
    if not os.path.exists(RAW_DATA_PATH):
        logging.error(f"Raw data file not found at {RAW_DATA_PATH}")
        return
    
    # Load raw CSV
    try:
        df = pd.read_csv(RAW_DATA_PATH)
        total_rows = len(df)
        logging.info(f"Loaded {total_rows} rows from raw CSV.")
        
        # 1. Validation: quantity > 0 and price > 0
        valid_mask = (df['quantity'] > 0) & (df['price'] > 0)
        invalid_rows_count = total_rows - valid_mask.sum()
        
        if invalid_rows_count > 0:
            logging.warning(f"Removing {invalid_rows_count} invalid rows (quantity or price <= 0).")
            df = df[valid_mask].copy()
        
        # 2. Remove duplicates
        initial_count = len(df)
        df.drop_duplicates(subset=['order_id'], inplace=True)
        duplicates_removed = initial_count - len(df)
        if duplicates_removed > 0:
            logging.info(f"Dropped {duplicates_removed} duplicate rows.")
        
        # 3. Convert order_date to DATE (not full datetime)
        df['order_date'] = pd.to_datetime(df['order_date']).dt.date
        
        # 4. Create revenue = quantity * price
        df['revenue'] = (df['quantity'] * df['price']).round(2)
        
        # Sort by date for better readability
        df.sort_values(by='order_date', inplace=True)
        
        # Save to processed CSV
        os.makedirs(os.path.dirname(PROCESSED_DATA_PATH), exist_ok=True)
        df.to_csv(PROCESSED_DATA_PATH, index=False)
        logging.info(f"Successfully processed {len(df)} rows. Saved to {PROCESSED_DATA_PATH}")
        
    except Exception as e:
        logging.error(f"Error during ETL process: {str(e)}")

if __name__ == "__main__":
    etl_process()
