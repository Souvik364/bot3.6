from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from data.storage import storage
from keyboards.inline import get_main_menu, get_language_keyboard
from states.user_states import UserStates

router = Router()

@router.callback_query(F.data.startswith("lang_"))
async def language_selected(callback: CallbackQuery, state: FSMContext):
    lang_code = callback.data.split("_")[1]
    user_id = callback.from_user.id
    
    await storage.update_user(user_id, language=lang_code)
    
    # We need to get the text for the selected language.
    # Since the middleware runs before the handler, the `_` in arguments is still using the OLD language (or default).
    # We should fetch the new text explicitly or just hardcode/reply generic.
    # But better to just use the new lang code to fetch text.
    from data.locales import get_text
    
    welcome_text = get_text(lang_code, "language_selected")
    
    await callback.answer(welcome_text)
    
    # Show main menu
    menus = await storage.get_menus()
    await callback.message.answer(
        get_text(lang_code, "welcome"),
        reply_markup=get_main_menu(lang_code, menus)
    )
    await state.clear()

@router.message(F.text == "/language")
async def cmd_language(message: Message):
    await message.answer("Select Language:", reply_markup=get_language_keyboard())
