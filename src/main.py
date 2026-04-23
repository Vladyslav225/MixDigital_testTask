import os
from dotenv import load_dotenv
from google.cloud import bigquery
from google.oauth2.service_account import Credentials as SACredentials

from src.etl.config_reader import get_sheet_client, read_config
from src.etl.extractor import extract
from src.etl.loader import load
from src.etl.reporter import write_log

load_dotenv()

def run() -> None:
    key_path       = os.environ["GCP_KEY_PATH"]
    project_id     = os.environ["GCP_PROJECT_ID"]
    spreadsheet_id = os.environ["SPREADSHEET_ID"]
    dataset_id     = os.environ["BQ_DATASET"]

    sheet_client = get_sheet_client(key_path)
    bq_creds = SACredentials.from_service_account_file(key_path)
    bq_client = bigquery.Client(credentials=bq_creds, project=project_id)

    config = read_config(sheet_client, spreadsheet_id)
    start_date = config["start_date"]
    end_date   = config["end_date"]
    table_id   = config["destination_table"]

    print(f"Config: {start_date} → {end_date}, table: {table_id}")

    rows_loaded = 0
    try:
        rows = extract(bq_client, start_date, end_date)
        print(f"Extracted {len(rows)} rows")

        rows_loaded = load(bq_client, project_id, dataset_id, table_id, rows, start_date, end_date)
        print(f"Loaded {rows_loaded} rows into {dataset_id}.{table_id}")

        write_log(sheet_client, spreadsheet_id, start_date, end_date, rows_loaded, "success")

    except Exception as e:
        write_log(sheet_client, spreadsheet_id, start_date, end_date, rows_loaded, f"error: {e}")
        raise


if __name__ == "__main__":
    run()