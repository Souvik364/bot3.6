import json
import asyncio
import os
from config import config

class JsonStorage:
    def __init__(self):
        self._lock = asyncio.Lock()
        self._ensure_files()

    def _ensure_files(self):
        """Ensure data files exist with default empty structures."""
        if not os.path.exists(config.DATA_DIR):
            os.makedirs(config.DATA_DIR)
        
        defaults = {
            config.USERS_FILE: {},
            config.MENUS_FILE: {"menus": []},
            config.SUBSCRIPTIONS_FILE: {}
        }
        
        for file_path, default_content in defaults.items():
            if not os.path.exists(file_path):
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(default_content, f, indent=4)

    async def _read_file(self, file_path):
        async with self._lock:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                return {}

    async def _write_file(self, file_path, data):
        async with self._lock:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)

    # --- User Methods ---
    async def get_user(self, user_id: int):
        data = await self._read_file(config.USERS_FILE)
        return data.get(str(user_id))

    async def update_user(self, user_id: int, **kwargs):
        data = await self._read_file(config.USERS_FILE)
        user_id_str = str(user_id)
        if user_id_str not in data:
            data[user_id_str] = {"id": user_id, "created_at": str(asyncio.get_event_loop().time())}
        
        data[user_id_str].update(kwargs)
        await self._write_file(config.USERS_FILE, data)
        return data[user_id_str]
        
    async def get_all_users(self):
        return await self._read_file(config.USERS_FILE)

    # --- Menu Methods ---
    async def get_menus(self):
        data = await self._read_file(config.MENUS_FILE)
        return data.get("menus", [])

    async def save_menus(self, menus):
        data = {"menus": menus}
        await self._write_file(config.MENUS_FILE, data)

    # --- Subscription Methods ---
    # We can store simple subscription status in users.json, 
    # but for expiry tracking, we might want a dedicated structure or just keep it in users.
    # The prompt mentions "subscription (expiry tracking... DB-ready)".
    # Let's keep it in users for simplicity or a separate file if it gets complex.
    # For now, let's assume it's part of the user object.

storage = JsonStorage()
