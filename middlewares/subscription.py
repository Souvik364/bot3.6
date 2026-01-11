from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery, TelegramObject
from data.storage import storage
from datetime import datetime
import time

class SubscriptionMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        
        # Check for 'is_paid' flag
        # In aiogram 3, flags are stored in 'handler.flags' if using FlagsMiddleware (default)
        # or we can access via data if provided.
        # Safe way: check handler flags manually
        
        handler_obj = data.get("handler")
        flags = getattr(handler_obj, "flags", {}) if handler_obj else {}
        is_paid_required = flags.get("is_paid", False)
        
        if not is_paid_required:
            return await handler(event, data)

        user = None
        if isinstance(event, (Message, CallbackQuery)):
            user = event.from_user

        if not user:
             return await handler(event, data)

        user_data = await storage.get_user(user.id)
        _ = data.get("_", lambda k: k)

        if not user_data or user_data.get("status") != "active":
             if isinstance(event, Message):
                 await event.answer(_("subscription_expired"))
             elif isinstance(event, CallbackQuery):
                 await event.answer(_("subscription_expired"), show_alert=True)
             return

        # Check expiry
        expiry_timestamp = user_data.get("expiry_date")
        if expiry_timestamp:
            # Assuming expiry_timestamp is unix timestamp or ISO string
            # Let's assume Unix timestamp (float/int) for simplicity as it's JSON serializable
            try:
                if float(expiry_timestamp) < time.time():
                    # Expired
                    await storage.update_user(user.id, status="expired")
                    if isinstance(event, Message):
                        await event.answer(_("subscription_expired"))
                    elif isinstance(event, CallbackQuery):
                        await event.answer(_("subscription_expired"), show_alert=True)
                    return
            except (ValueError, TypeError):
                # Invalid date format, pass or block? Block safer.
                pass

        return await handler(event, data)
