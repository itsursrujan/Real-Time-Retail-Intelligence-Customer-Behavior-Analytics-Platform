import os
import sys
import logging
from google.cloud import bigquery
from google.oauth2 import service_account
from dotenv import load_dotenv

# Add root directory to sys.path for importing config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.gcp_config import PROJECT_ID, KEY_PATH

# Setup Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def verify_connection():
    logging.info("Starting BigQuery connection verification...")
    
    # 1. Check if key path exists
    if not os.path.exists(KEY_PATH):
        logging.error(f"GCP Key file not found at {KEY_PATH}")
        print(f"\n[ERROR] Key file missing: {KEY_PATH}")
        print("Please place your BigQuery Service Account JSON key in the config folder as 'gcp-key.json'.")
        return

    # 2. Attempt to initialize client
    try:
        credentials = service_account.Credentials.from_service_account_file(KEY_PATH)
        client = bigquery.Client(credentials=credentials, project=PROJECT_ID)
        logging.info(f"Connecting to project: {PROJECT_ID}")
        
        # 3. Test API call: List datasets
        datasets = list(client.list_datasets())
        logging.info(f"Successfully connected! Found {len(datasets)} datasets.")
        
        print(f"\n[SUCCESS] Connection verified to GCP Project: {PROJECT_ID}")
        if datasets:
            print("Accessible Datasets:")
            for dataset in datasets:
                print(f" - {dataset.dataset_id}")
        else:
            print("No datasets found in this project, but the connection is working.")
            
    except Exception as e:
        logging.error(f"BigQuery connection failed: {str(e)}")
        print(f"\n[FAILURE] Connection error: {str(e)}")

if __name__ == "__main__":
    verify_connection()
