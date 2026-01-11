from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from states.user_states import UserStates
from states.admin_states import AdminStates
from config import config

router = Router()

@router.callback_query(F.data == "support")
async def start_support(callback: CallbackQuery, state: FSMContext, _):
    text_func = _
    await callback.message.answer(text_func("email_prompt").replace("email", "message")) # Reusing prompt or add new one
    # Actually let's just say "Please send your message"
    await callback.message.answer("Please send your support message / कृपया अपना संदेश भेजें:")
    await state.set_state(UserStates.waiting_for_support_message)
    await callback.answer()

@router.message(UserStates.waiting_for_support_message)
async def process_support_message(message: Message, state: FSMContext, bot: Bot):
    # Forward to admins
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Reply", callback_data=f"reply_{message.from_user.id}")]
    ])
    
    for admin_id in config.ADMIN_IDS:
        try:
            await bot.send_message(
                chat_id=admin_id,
                text=f"Support Message from {message.from_user.full_name} (ID: {message.from_user.id}):\n\n{message.text}",
                reply_markup=kb
            )
        except:
            pass
            
    await message.answer("Message sent to support! We will reply shortly.")
    await state.clear()

# Admin Reply Flow
@router.callback_query(F.data.startswith("reply_"))
async def admin_reply_click(callback: CallbackQuery, state: FSMContext):
    user_id = callback.data.split("_")[1]
    await state.update_data(reply_to_user_id=user_id)
    await callback.message.answer(f"Enter reply for User {user_id}:")
    await state.set_state(AdminStates.waiting_for_reply_message)
    await callback.answer()

@router.message(AdminStates.waiting_for_reply_message)
async def admin_send_reply(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    user_id = data.get("reply_to_user_id")
    
    try:
        await bot.send_message(user_id, f"Support Reply:\n\n{message.text}")
        await message.answer("Reply sent!")
    except Exception as e:
        await message.answer(f"Failed to send: {e}")
        
    await state.clear()
