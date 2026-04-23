from datetime import datetime, timezone
import gspread

def write_log(
    client: gspread.Client,
    spreadsheet_id: str,
    start_date: str,
    end_date: str,
    rows_loaded: int,
    status: str,
) -> None:
    sheet = client.open_by_key(spreadsheet_id).worksheet("run_log")
    sheet.append_row([
        datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
        start_date,
        end_date,
        rows_loaded,
        status,
    ])