import mysql.connector
import pandas as pd
import os
import sys
import logging
from mysql.connector import Error

# Add root directory to sys.path for importing config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.db_config import DB_CONFIG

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

def load_data_to_mysql():
    logging.info("Starting data load to MySQL...")
    
    # Check if processed data exists
    if not os.path.exists(PROCESSED_DATA_PATH):
        logging.error(f"Processed data file not found at {PROCESSED_DATA_PATH}")
        return

    # Load and prepare data
    try:
        df = pd.read_csv(PROCESSED_DATA_PATH)
        data_to_insert = df.to_dict('records')
        data_tuples = [
            (
                int(r['order_id']), 
                int(r['customer_id']), 
                int(r['product_id']), 
                int(r['quantity']), 
                float(r['price']), 
                str(r['order_date']), 
                float(r['revenue'])
            ) for r in data_to_insert
        ]
        logging.info(f"Prepared {len(data_tuples)} records for MySQL ingestion.")
    except Exception as e:
        logging.error(f"Error preparing data: {str(e)}")
        return

    # Database operations
    connection = None
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            cursor = connection.cursor()
            
            # 1. Automate Table Creation if it doesn't exist
            cursor.execute("SHOW TABLES LIKE 'orders'")
            if not cursor.fetchone():
                logging.info("Table 'orders' not found. Creating table from sql/schema.sql...")
                schema_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'sql', 'schema.sql')
                if os.path.exists(schema_path):
                    with open(schema_path, 'r') as f:
                        schema_commands = f.read().split(';')
                        for command in schema_commands:
                            if command.strip() and "USE retail" not in command:
                                cursor.execute(command)
                    logging.info("Table 'orders' created successfully.")
                else:
                    logging.error(f"Schema file not found at {schema_path}")
                    return

            # 2. TRUNCATE Table before insertion to avoid duplicates
            logging.info("Truncating table 'orders' before loading new data...")
            cursor.execute("TRUNCATE TABLE orders")
            connection.commit()

            # 3. Prepare Insert Query
            insert_query = """
            INSERT INTO orders (order_id, customer_id, product_id, quantity, price, order_date, revenue)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE 
                customer_id=VALUES(customer_id),
                product_id=VALUES(product_id),
                quantity=VALUES(quantity),
                price=VALUES(price),
                order_date=VALUES(order_date),
                revenue=VALUES(revenue)
            """
            
            # 4. Batch Ingestion (1000 rows per batch)
            batch_size = 1000
            total_affected: int = 0
            
            # Using a slightly different batching loop to satisfy linter
            num_records = len(data_tuples)
            for i in range(0, num_records, batch_size):
                end_index = min(i + batch_size, num_records)
                batch = data_tuples[i:end_index]
                try:
                    cursor.executemany(insert_query, batch)
                    connection.commit()
                    # Explicitly convert to int to satisfy linter
                    row_count = int(cursor.rowcount) if cursor.rowcount is not None else 0
                    total_affected += row_count
                    logging.info(f"Successfully processed batch {i // batch_size + 1}. Affected rows so far: {total_affected}")
                except Error as err:
                    logging.error(f"Error in batch {i // batch_size + 1}: {err}")
                    connection.rollback()
                
            cursor.close()
            logging.info(f"MySQL loading completed. Total records processed: {num_records}")
            
    except Error as err:
        logging.error(f"Database connection failure: {err}")
    finally:
        if connection and connection.is_connected():
            connection.close()
            logging.info("MySQL connection closed.")

if __name__ == "__main__":
    load_data_to_mysql()
