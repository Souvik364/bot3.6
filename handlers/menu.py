from aiogram import Router, F
from aiogram.types import CallbackQuery
from data.storage import storage

router = Router()

@router.callback_query(F.data.startswith("menu_"), flags={"is_paid": True})
async def show_dynamic_menu(callback: CallbackQuery, _):
    try:
        menu_id = int(callback.data.split("_")[1])
        menus = await storage.get_menus()
        
        menu = next((m for m in menus if m['id'] == menu_id), None)
        
        if menu:
            await callback.message.answer(menu['content'])
        else:
            await callback.message.answer("Menu not found.")
            
        await callback.answer()
    except Exception:
        await callback.answer("Error loading menu.")
