import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_db_config():
    config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD'),
        'database': os.getenv('DB_NAME', 'retail')
    }
    
    # Validation
    if not config['password']:
        raise ValueError("DB_PASSWORD missing in environment variables.")
        
    return config

DB_CONFIG = get_db_config()
