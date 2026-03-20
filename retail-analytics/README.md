# Real-Time Retail Intelligence & Customer Behavior Analytics Platform

## Project Overview
This platform provides end-to-end data analytics, from synthetic data generation to MySQL storage and BigQuery integration.

## Project Structure
- `data/`: Raw and processed datasets.
- `scripts/`: Python scripts for data generation, ETL, and loading.
- `sql/`: Database schema and analytical queries.
- `config/`: Configuration files for database and GCP.
- `logs/`: Application logs.

## Setup Instructions

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Database Configuration**:
   Update `config/db_config.py` with your MySQL credentials.
   Ensure MySQL is running and the `retail` database exists.

3. **GCP Configuration**:
   Place your service account JSON key at `config/gcp-key.json`.
   Set the environment variable:
   ```powershell
   $env:GOOGLE_APPLICATION_CREDENTIALS="config/gcp-key.json"
   ```

## Execution Order
Run the scripts in the following order:
1. `python scripts/generate_data.py`
2. `python scripts/etl.py`
3. Execute `sql/schema.sql` in MySQL
4. `python scripts/load_mysql.py`
5. `python scripts/analysis.py`
6. `python scripts/load_bigquery.py`
