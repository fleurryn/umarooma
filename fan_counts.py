import os
import json
import requests
import gspread
from datetime import datetime
from oauth2client.service_account import ServiceAccountCredentials

CIRCLE_ID = "369024711"
API_URL = f"https://chronogenesis.net/club_profile?circle_id={CIRCLE_ID}"
SPREADSHEET_NAME = "Fan Counts"

def main():
    # Load Google credentials
    creds_json = os.getenv("GOOGLE_CREDENTIALS")
    creds_dict = json.loads(creds_json)

    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
    client = gspread.authorize(creds)

    sheet = client.open(SPREADSHEET_NAME).sheet1

    # Get today's date
    today = datetime.now().strftime("%Y-%m-%d")

    # Fetch API data
    res = requests.get(API_URL)
    res.raise_for_status()
    data = res.json()

    members = data["club_friend_profile"]

    # --- Step 1: Ensure header has today's date ---
    header = sheet.row_values(1)
    if today not in header:
        sheet.update_cell(1, len(header) + 1, today)  # add new date column

    # Find index of today’s column
    header = sheet.row_values(1)  # refresh
    col_idx = header.index(today) + 1

    # --- Step 2: Write each member's fan count ---
    for i, member in enumerate(members, start=2):  # start=2 because row 1 is header
        name_cell = sheet.cell(i, 1).value

        if not name_cell:
            # If this row is empty, add member name
            sheet.update_cell(i, 1, member["name"])
            name_cell = member["name"]

        if name_cell == member["name"]:
            # Write fan count under the date column
            sheet.update_cell(i, col_idx, member["fan_count"])

if __name__ == "__main__":
    main()
