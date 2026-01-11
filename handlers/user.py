from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from data.storage import storage
from keyboards.inline import get_main_menu, get_language_keyboard
from states.user_states import UserStates

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, _):
    user_id = message.from_user.id
    user_data = await storage.get_user(user_id)

    if not user_data:
        # New user
        await storage.update_user(
            user_id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            status="free"
        )
        # Force language selection
        await message.answer(
            "Welcome! Please select your language / स्वागत है! कृपया अपनी भाषा चुनें / স্বাগতম! আপনার ভাষা নির্বাচন করুন",
            reply_markup=get_language_keyboard()
        )
        await state.set_state(UserStates.waiting_for_language)
    else:
        # Existing user
        menus = await storage.get_menus()
        user_lang = user_data.get("language", "en")
        
        # We need to use the `_` helper from middleware, but here I passed `_` as a dict
        # In middleware: data["_"] = lambda key: ...
        # So in handler arguments, I should ask for `_` which is the function.
        # But wait, aiogram dependency injection uses names.
        # Let's fix the signature.
        
        text_func = _ # This is the lambda injected by middleware
        
        await message.answer(
            text_func("welcome"),
            reply_markup=get_main_menu(user_lang, menus)
        )

@router.callback_query(F.data == "cancel")
async def callback_cancel(callback: CallbackQuery, state: FSMContext, _):
    await state.clear()
    text_func = _
    await callback.message.edit_text(text_func("cancelled"))

@router.message(Command("help"))
async def cmd_help(message: Message, _):
    text_func = _
    await message.answer(text_func("support")) # Placeholder for help text

@router.message(Command("status"))
async def cmd_status(message: Message, _):
    user_data = await storage.get_user(message.from_user.id)
    text_func = _
    status = user_data.get("status", "free")
    expiry = user_data.get("expiry_date", "N/A")
    
    await message.answer(
        f"{text_func('status')}: {status}\nExpiry: {expiry}"
    )

@router.callback_query(F.data == "profile")
async def callback_profile(callback: CallbackQuery, _):
    user_data = await storage.get_user(callback.from_user.id)
    text_func = _
    
    status = user_data.get("status", "free")
    plan = user_data.get("plan", "None")
    
    await callback.message.answer(
        f"{text_func('profile')}\n\nID: {callback.from_user.id}\nPlan: {plan}\nStatus: {status}"
    )
