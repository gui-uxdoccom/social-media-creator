import gspread
from google.oauth2.service_account import Credentials
import pandas as pd
from app.logger import log_error

SCOPE = [
    "https://www.googleapis.com/auth/spreadsheets.readonly",
    "https://www.googleapis.com/auth/drive.readonly"
]
SHEET_NAME = "MAD Post Plan"
CREDENTIALS_PATH = "credentials.json"

def fetch_calendar_plan():
    """Fetch calendar plan from Google Sheets using modern Google Auth."""
    try:
        creds = Credentials.from_service_account_file(CREDENTIALS_PATH, scopes=SCOPE)
        client = gspread.authorize(creds)

        sheet = client.open(SHEET_NAME).sheet1
        data = sheet.get_all_records()
        df = pd.DataFrame(data)

        return df
    except Exception as e:
        error_msg = f"Failed to fetch calendar plan from Google Sheets: {e}"
        log_error(error_msg, exception=e, module_name="calendar_reader.fetch_calendar_plan")
        print(f"[ERROR] Failed to fetch calendar plan: {e}")
        return pd.DataFrame()  # Return empty DataFrame on error

def get_today_post():
    df = fetch_calendar_plan()
    today = pd.Timestamp.now().normalize()
    match = df[pd.to_datetime(df["Date"]).dt.normalize() == today]

    if not match.empty:
        return match.iloc[0].to_dict()
    return None
