import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

PROJECT_ID = os.getenv('GCP_PROJECT_ID', 'retail-490804')
DATASET_ID = os.getenv('GCP_DATASET', 'retail_dataset')
TABLE_ID = os.getenv('GCP_TABLE', 'orders')
LOCATION = os.getenv('GCP_LOCATION', 'asia-south1')

# Service Account JSON path
KEY_PATH = os.getenv('GOOGLE_APPLICATION_CREDENTIALS', 'config/gcp-key.json')
