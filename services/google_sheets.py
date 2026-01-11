import gspread
from google.oauth2.service_account import Credentials
from config import config
import logging

logger = logging.getLogger(__name__)

class GoogleSheetsService:
    def __init__(self):
        self.scope = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
        self.client = None
        self.sheet = None

    async def connect(self):
        """Connect to Google Sheets. Call this on startup."""
        try:
            if not os.path.exists(config.GOOGLE_SHEETS_CREDENTIALS_PATH):
                logger.warning(f"Google Sheets credentials not found at {config.GOOGLE_SHEETS_CREDENTIALS_PATH}")
                return

            creds = Credentials.from_service_account_file(
                config.GOOGLE_SHEETS_CREDENTIALS_PATH, scopes=self.scope
            )
            self.client = gspread.authorize(creds)
            
            if config.GOOGLE_SHEET_ID:
                self.sheet = self.client.open_by_key(config.GOOGLE_SHEET_ID).sheet1
                logger.info("Connected to Google Sheets successfully.")
            else:
                logger.warning("GOOGLE_SHEET_ID not set.")
                
        except Exception as e:
            logger.error(f"Failed to connect to Google Sheets: {e}")

    async def append_user(self, user_data: dict):
        """
        Append user data to the sheet.
        Expected keys: telegram_id, name, username, email, plan, status, date
        """
        if not self.sheet:
            logger.warning("Google Sheet not connected, skipping save.")
            return

        try:
            # Running synchronous gspread call in executor to be async-friendly
            await asyncio.to_thread(
                self.sheet.append_row,
                [
                    user_data.get("telegram_id"),
                    user_data.get("name"),
                    user_data.get("username"),
                    user_data.get("email"),
                    user_data.get("plan"),
                    user_data.get("status"),
                    user_data.get("date")
                ]
            )
        except Exception as e:
            logger.error(f"Failed to append to Google Sheets: {e}")

# Global instance
sheets_service = GoogleSheetsService()
import asyncio
import os
