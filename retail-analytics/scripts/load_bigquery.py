import pandas as pd
import os
import sys
import logging
from google.cloud import bigquery
from google.oauth2 import service_account

# Add root directory to sys.path for importing config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.gcp_config import PROJECT_ID, DATASET_ID, TABLE_ID, KEY_PATH, LOCATION

# Configuration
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

def load_data_to_bigquery():
    logging.info("Starting data load to BigQuery...")
    
    # Check if processed data exists
    if not os.path.exists(PROCESSED_DATA_PATH):
        logging.error(f"Processed data file not found at {PROCESSED_DATA_PATH}")
        return

    # Authenticate and initialize client
    try:
        if not os.path.exists(KEY_PATH):
            logging.error(f"GCP Key file not found at {KEY_PATH}. Please provide the service account JSON.")
            return

        credentials = service_account.Credentials.from_service_account_file(KEY_PATH)
        client = bigquery.Client(credentials=credentials, project=PROJECT_ID)
        logging.info("BigQuery client initialized.")
        
        # Define Explicit Schema
        schema = [
            bigquery.SchemaField("order_id", "INTEGER"),
            bigquery.SchemaField("customer_id", "INTEGER"),
            bigquery.SchemaField("product_id", "INTEGER"),
            bigquery.SchemaField("quantity", "INTEGER"),
            bigquery.SchemaField("price", "FLOAT"),
            bigquery.SchemaField("order_date", "DATE"),
            bigquery.SchemaField("revenue", "FLOAT"),
        ]
        
        dataset_ref = client.dataset(DATASET_ID)
        table_ref = dataset_ref.table(TABLE_ID)
        
        # Job configuration
        job_config = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.CSV,
            skip_leading_rows=1,
            schema=schema,
            write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE
        )
        
        # Open and load the file
        with open(PROCESSED_DATA_PATH, "rb") as source_file:
            job = client.load_table_from_file(
                source_file,
                table_ref,
                job_config=job_config,
                location=LOCATION
            )
            
        logging.info(f"BigQuery load job {job.job_id} started. Waiting for completion...")
        job.result()  # Waits for the job to complete
        
        # Verify load
        table = client.get_table(table_ref)
        logging.info(f"Successfully loaded {table.num_rows} rows to BigQuery table {PROJECT_ID}.{DATASET_ID}.{TABLE_ID}.")
        
    except Exception as e:
        logging.error(f"BigQuery load failed: {str(e)}")

if __name__ == "__main__":
    load_data_to_bigquery()
