import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime
from config.sheet_config import SHEET_NAME

def connect_sheet():
    scope = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive"
    ]

    creds = ServiceAccountCredentials.from_json_keyfile_name(
        "config/credentials.json", scope
    )

    client = gspread.authorize(creds)
    sheet = client.open(SHEET_NAME).sheet1
    return sheet


def insert_data(data):
    sheet = connect_sheet()

    row = [
        data.get("name", ""),
        data.get("company", ""),
        data.get("phone", ""),
        data.get("email", ""),
        data.get("address", ""),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ]

    sheet.append_row(row)
