import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    ADMIN_IDS = [int(x.strip()) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]
    
    # Google Sheets
    GOOGLE_SHEETS_CREDENTIALS_PATH = os.getenv("GOOGLE_SHEETS_CREDENTIALS_PATH", "credentials.json")
    GOOGLE_SHEET_ID = os.getenv("GOOGLE_SHEET_ID")
    
    # Server
    PORT = int(os.getenv("PORT", 8080))
    
    # Storage
    DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
    USERS_FILE = os.path.join(DATA_DIR, "users.json")
    MENUS_FILE = os.path.join(DATA_DIR, "menus.json")
    SUBSCRIPTIONS_FILE = os.path.join(DATA_DIR, "subscriptions.json")

config = Config()

if not config.BOT_TOKEN:
    raise ValueError("BOT_TOKEN environment variable is not set")
