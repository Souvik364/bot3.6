# Modular Telegram Bot

A production-ready, modular Telegram bot built with `aiogram` v3, designed for deployment on Render.

## Features
- **Modular Architecture**: Separate modules for User, Admin, Payment, Support, etc.
- **Dynamic Menus**: Admins can add/remove menu items.
- **Multi-language**: English, Hindi, Bengali (extensible).
- **Payment System**: QR generation, Plan selection, Screenshot verification, Subscription expiry.
- **Email Collection**: Post-payment email verification and storage.
- **Google Sheets Integration**: Autosaves user data to Google Sheets.
- **Admin Dashboard**: Approve/Reject payments, Broadcast, Manage menus.
- **Health Server**: Built-in aiohttp server for Render keep-alive.

## Deployment on Render

1. **Create a Web Service**:
   - Connect your repo.
   - Select `Python 3` runtime.
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python main.py`

2. **Environment Variables**:
   Add the following in the "Environment" tab:
   - `BOT_TOKEN`: Your Telegram Bot Token.
   - `ADMIN_IDS`: Comma-separated admin IDs (e.g., `123456,789012`).
   - `GOOGLE_SHEET_ID`: ID of your Google Sheet.
   - `GOOGLE_SHEETS_CREDENTIALS_PATH`: `/etc/secrets/credentials.json`
   - `PORT`: `10000` (or default).

3. **Secret Files**:
   - Create a "Secret File" named `credentials.json` mounted at `/etc/secrets/credentials.json`.
   - Paste the content of your Google Service Account JSON.

## Local Development

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Create `.env` file (see `.env.example`).
3. Run the bot:
   ```bash
   python main.py
   ```

## Folder Structure
- `handlers/`: Bot logic (User, Admin, Payment, etc.)
- `middlewares/`: Custom middlewares (Language, Subscription)
- `services/`: External services (Google Sheets, QR)
- `data/`: Storage (JSON files, Locales)
- `keyboards/`: Inline keyboards
- `states/`: FSM States

## Post-Payment Flow
1. User selects plan -> QR generated.
2. User uploads screenshot.
3. Admin receives notification -> Clicks "Approve".
4. Bot asks User for Email.
5. User enters Email -> Bot saves to Sheets & Activates Subscription.
