from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery, TelegramObject
from data.storage import storage
from data.locales import get_text

class LanguageMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        user = None
        if isinstance(event, (Message, CallbackQuery)):
            user = event.from_user
        
        if user:
            user_data = await storage.get_user(user.id)
            lang = user_data.get("language", "en") if user_data else "en"
        else:
            lang = "en"

        # Inject helper for easy translation
        # usage in handler: text = _("welcome")
        data["_"] = lambda key: get_text(lang, key)
        data["user_lang"] = lang
        
        return await handler(event, data)
