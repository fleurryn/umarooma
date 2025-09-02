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
    # Load Google credentials from GitHub secret
    creds_json = os.getenv("GOOGLE_CREDENTIALS")
    creds_dict = json.loads(creds_json)

    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
    client = gspread.authorize(creds)

    sheet = client.open(SPREADSHEET_NAME).sheet1

    # Fetch API data
    res = requests.get(API_URL)
    res.raise_for_status()
    data = res.json()

    today = datetime.now().strftime("%Y-%m-%d")

    # Write each member’s fan count
    for member in data["club_friend_profile"]:
        sheet.append_row([today, member["name"], member["fan_count"]])

if __name__ == "__main__":
    main()
