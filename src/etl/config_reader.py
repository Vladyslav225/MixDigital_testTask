import gspread
from google.oauth2.service_account import Credentials

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

def get_sheet_client(key_path: str) -> gspread.Client:
    creds = Credentials.from_service_account_file(key_path, scopes=SCOPES)
    return gspread.authorize(creds)

def read_config(client: gspread.Client, spreadsheet_id: str) -> dict:
    sheet = client.open_by_key(spreadsheet_id).worksheet("config")
    records = sheet.get_all_records()
    if not records:
        raise ValueError("Sheet 'config' is empty — add start_date, end_date, destination_table.")

    row = records[0]
    start_date = row["start_date"]
    end_date   = row["end_date"]

    if start_date > end_date:
        raise ValueError(f"start_date ({start_date}) must be <= end_date ({end_date}).")

    return {
        "start_date": start_date,
        "end_date": end_date,
        "destination_table": row["destination_table"],
    }