import os
import sys
import logging
import argparse

# Configuration: Add the project directory to sys.path for internal imports
PROJECT_ROOT = os.path.join(os.getcwd(), 'retail-analytics')
sys.path.append(PROJECT_ROOT)

# Setup Logging for Orchestration
os.makedirs(os.path.join(PROJECT_ROOT, 'logs'), exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(PROJECT_ROOT, 'logs', 'app.log')),
        logging.StreamHandler()
    ]
)

# Import our modular script functions
try:
    from scripts.generate_data import generate_data
    from scripts.etl import etl_process
    from scripts.load_mysql import load_data_to_mysql
    from scripts.load_bigquery import load_data_to_bigquery
    from scripts.analysis import run_analysis
    from scripts.verify_bq import verify_connection
    from dashboard.serve_dashboard import serve as start_dashboard
except ImportError as e:
    logging.error(f"Failed to import project modules: {e}")
    sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="Real-Time Retail Intelligence Orchestrator")
    parser.add_argument('--phase', type=str, choices=['all', 'generate', 'etl', 'mysql', 'bigquery', 'analysis', 'verify', 'dashboard'],
                        default='all', help="Specifically run one phase of the pipeline")
    
    args = parser.parse_args()
    
    # Change CWD to project root so relative paths (data/logs) work as expected
    os.chdir(PROJECT_ROOT)
    
    logging.info(f"--- Starting Pipeline Execution: {args.phase.upper()} ---")

    try:
        if args.phase in ['all', 'verify']:
            logging.info("Step 0: Verifying GCP/BigQuery Connection...")
            verify_connection()

        if args.phase in ['all', 'generate']:
            logging.info("Step 1: Generating Synthetic Dataset...")
            generate_data()

        if args.phase in ['all', 'etl']:
            logging.info("Step 2: Running ETL Pre-processing...")
            etl_process()

        if args.phase in ['all', 'mysql']:
            logging.info("Step 3: Loading Cleaned Data to MySQL...")
            load_data_to_mysql()

        if args.phase in ['all', 'bigquery']:
            logging.info("Step 4: Loading Data to BigQuery Cloud...")
            load_data_to_bigquery()

        if args.phase in ['all', 'analysis']:
            logging.info("Step 5: Generating Analytical Reports & Visuals...")
            run_analysis()

        if args.phase in ['all', 'dashboard']:
            logging.info("Step 6: Launching Retail Intelligence Dashboard...")
            start_dashboard()
            
        logging.info(f"--- Pipeline Execution Completed Successfully: {args.phase.upper()} ---")
        
    except Exception as e:
        logging.error(f"Pipeline failed at phase {args.phase}: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()
