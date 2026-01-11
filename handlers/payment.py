import asyncio
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, BufferedInputFile
from aiogram.fsm.context import FSMContext
from data.storage import storage
from keyboards.inline import get_payment_plans, get_cancel_keyboard, get_admin_approval_keyboard, get_main_menu
from states.user_states import UserStates
from services.qr_generator import qr_service
from config import config
import time
import re

router = Router()

# TODO: Add to config
UPI_VPA = "example@upi"
UPI_NAME = "ModularBot Service"

PLANS = {
    "plan_1m": {"name": "1 Month", "amount": 10.0, "duration": 30},
    "plan_3m": {"name": "3 Months", "amount": 25.0, "duration": 90},
    "plan_6m": {"name": "6 Months", "amount": 45.0, "duration": 180},
}

@router.callback_query(F.data == "subscribe")
async def show_plans(callback: CallbackQuery, _):
    text_func = _
    await callback.message.answer(
        text_func("select_plan"),
        reply_markup=get_payment_plans(callback.from_user.language_code or "en")
    )

@router.callback_query(F.data.startswith("plan_"))
async def plan_selected(callback: CallbackQuery, state: FSMContext, _):
    plan_id = callback.data
    plan = PLANS.get(plan_id)
    if not plan:
        return

    text_func = _
    
    # Generate QR
    upi_str = qr_service.generate_upi_string(
        vpa=UPI_VPA,
        name=UPI_NAME,
        amount=plan["amount"],
        note=f"Sub {plan_id} {callback.from_user.id}"
    )
    qr_bio = await qr_service.generate_qr_image(upi_str)
    
    msg = await callback.message.answer_photo(
        photo=BufferedInputFile(qr_bio.read(), filename="qr.png"),
        caption=f"{text_func('pay_prompt')}\nAmount: {plan['amount']}\n\n{text_func('upload_screenshot')}",
        reply_markup=get_cancel_keyboard(callback.from_user.language_code or "en")
    )
    
    await state.update_data(selected_plan=plan_id, payment_start_time=time.time())
    await state.set_state(UserStates.waiting_for_screenshot)
    
    # 5-minute timer to expire session
    asyncio.create_task(payment_timer(state, msg, text_func))

async def payment_timer(state: FSMContext, message: Message, text_func):
    await asyncio.sleep(300) # 5 minutes
    current_state = await state.get_state()
    if current_state == UserStates.waiting_for_screenshot:
        await state.clear()
        try:
            await message.edit_caption(caption=f"{message.caption}\n\n[Expired]")
            await message.answer("Payment session expired. Please try again.")
        except:
            pass

@router.message(UserStates.waiting_for_screenshot, F.photo)
async def process_screenshot(message: Message, state: FSMContext, bot: Bot, _):
    data = await state.get_data()
    plan_id = data.get("selected_plan")
    
    text_func = _
    
    # Forward to admins
    for admin_id in config.ADMIN_IDS:
        try:
            await bot.send_photo(
                chat_id=admin_id,
                photo=message.photo[-1].file_id,
                caption=f"New Payment!\nUser: {message.from_user.id} (@{message.from_user.username})\nPlan: {plan_id}",
                reply_markup=get_admin_approval_keyboard(message.from_user.id, plan_id)
            )
        except Exception as e:
            print(f"Failed to send to admin {admin_id}: {e}")
            
    await message.answer(text_func("payment_received"))
    # We stay in state? No, clear state or wait?
    # User is waiting for admin approval. We can clear state or keep it.
    # If we clear, how do we handle the "Approve" -> "Request Email" flow?
    # The Admin handler will trigger a message to the user.
    # So we can clear the user's state here.
    await state.clear()

@router.callback_query(F.data == "cancel_payment")
async def cancel_payment(callback: CallbackQuery, state: FSMContext, _: dict):
    await state.clear()
    await callback.message.delete()
    await callback.message.answer("Payment cancelled.")

# --- Email Collection Flow (Triggered by Admin Action) ---
# This handler catches the email input
@router.message(UserStates.waiting_for_email)
async def process_email(message: Message, state: FSMContext, _):
    email = message.text.strip()
    # Basic validation
    if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        await message.answer(_("invalid_email"))
        return

    data = await state.get_data()
    plan_id = data.get("plan_id")
    plan = PLANS.get(plan_id)
    
    # Activate Subscription
    days = plan["duration"]
    expiry = time.time() + (days * 86400)
    
    from datetime import datetime
    
    user_data = {
        "telegram_id": message.from_user.id,
        "name": message.from_user.full_name,
        "username": message.from_user.username,
        "email": email,
        "plan": plan_id,
        "status": "active",
        "date": str(datetime.now()),
        "expiry_date": expiry
    }
    
    # Update Local Storage
    await storage.update_user(
        message.from_user.id,
        email=email,
        status="active",
        plan=plan_id,
        expiry_date=expiry
    )
    
    # Save to Google Sheets
    from services.google_sheets import sheets_service
    await sheets_service.append_user(user_data)
    
    await message.answer(_("setup_complete"))
    await state.clear()
