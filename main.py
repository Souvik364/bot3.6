import asyncio
import logging
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import config
from middlewares.language import LanguageMiddleware
from middlewares.subscription import SubscriptionMiddleware
from middlewares.throttling import ThrottlingMiddleware
from services.google_sheets import sheets_service
from handlers import user, admin, payment, menu, language, support

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def health_check(request):
    return web.Response(text="OK", status=200)

async def start_health_server():
    app = web.Application()
    app.router.add_get("/", health_check)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", config.PORT)
    await site.start()
    logger.info(f"Health server started on port {config.PORT}")

async def on_startup(bot: Bot):
    await sheets_service.connect()
    logger.info("Bot started and services connected.")

async def main():
    # Initialize Bot and Dispatcher
    bot = Bot(token=config.BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())

    # Middlewares
    dp.message.outer_middleware(ThrottlingMiddleware())
    dp.message.outer_middleware(LanguageMiddleware())
    dp.callback_query.outer_middleware(LanguageMiddleware())
    
    # Subscription middleware usually inner to have access to user state/data? 
    # Or outer if it blocks early. 
    # But it needs `data` populated by LanguageMiddleware if it uses translation?
    # Yes, order matters.
    dp.message.middleware(SubscriptionMiddleware())
    dp.callback_query.middleware(SubscriptionMiddleware())

    # Routers
    dp.include_router(admin.router) # Admin first to capture commands
    dp.include_router(language.router)
    dp.include_router(user.router)
    dp.include_router(payment.router)
    dp.include_router(menu.router)
    dp.include_router(support.router)

    # Startup
    await start_health_server()
    await on_startup(bot)

    # Start Polling
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped!")
