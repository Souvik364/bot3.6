from aiogram import Router, F, Bot
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.base import StorageKey
from config import config
from states.user_states import UserStates
from states.admin_states import AdminStates
from data.storage import storage
from keyboards.inline import get_main_menu

router = Router()

# Middleware or Filter to check admin
def is_admin(user_id):
    return user_id in config.ADMIN_IDS

@router.message(Command("admin"))
async def cmd_admin(message: Message):
    if not is_admin(message.from_user.id):
        return
    await message.answer("Admin Dashboard:\n/addmenu - Add Menu Item\n/delmenu - Delete Menu Item\n/broadcast - Broadcast Message")

# --- Payment Approval ---
@router.callback_query(F.data.startswith("approve_"))
async def admin_approve_payment(callback: CallbackQuery, state: FSMContext, bot: Bot):
    if not is_admin(callback.from_user.id):
        return

    # Data: approve_{user_id}_{plan}
    parts = callback.data.split("_")
    user_id = int(parts[1])
    plan_id = parts[2]
    
    # Notify User and Request Email
    try:
        await bot.send_message(
            user_id, 
            "Payment Approved! Please enter your email address to activate your subscription."
        )
        
        # Set User State to waiting_for_email
        # We use the storage from the current admin's state context
        user_key = StorageKey(bot_id=bot.id, chat_id=user_id, user_id=user_id)
        user_state = FSMContext(storage=state.storage, key=user_key)
        
        await user_state.set_state(UserStates.waiting_for_email)
        await user_state.update_data(plan_id=plan_id)
        
        await callback.message.edit_text(f"Approved payment for User {user_id} (Plan: {plan_id}). Waiting for email.")
    except Exception as e:
        await callback.message.answer(f"Error notifying user: {e}")

@router.callback_query(F.data.startswith("reject_"))
async def admin_reject_payment(callback: CallbackQuery, bot: Bot):
    if not is_admin(callback.from_user.id):
        return

    user_id = int(callback.data.split("_")[1])
    
    try:
        await bot.send_message(user_id, "Your payment was rejected. Please contact support.")
        await callback.message.edit_text(f"Rejected payment for User {user_id}.")
    except Exception as e:
        await callback.message.answer(f"Error notifying user: {e}")

# --- Dynamic Menu Management ---
@router.message(Command("addmenu"))
async def cmd_addmenu(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id): return
    await message.answer("Enter menu name:")
    await state.set_state(AdminStates.waiting_for_menu_name)

@router.message(AdminStates.waiting_for_menu_name)
async def menu_name_entered(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Enter menu content (text):")
    await state.set_state(AdminStates.waiting_for_menu_content)

@router.message(AdminStates.waiting_for_menu_content)
async def menu_content_entered(message: Message, state: FSMContext):
    data = await state.get_data()
    name = data['name']
    content = message.text
    
    # Save to storage
    menus = await storage.get_menus()
    new_id = len(menus) + 1
    menus.append({"id": new_id, "name": name, "content": content})
    await storage.save_menus(menus)
    
    await message.answer(f"Menu '{name}' added!")
    await state.clear()

@router.message(Command("delmenu"))
async def cmd_delmenu(message: Message):
    if not is_admin(message.from_user.id): return
    # Basic implementation: List menus with IDs to delete
    menus = await storage.get_menus()
    text = "Menus:\n" + "\n".join([f"{m['id']}: {m['name']}" for m in menus])
    text += "\n\nUse /delmenu_ID to delete (e.g. /delmenu_1)"
    await message.answer(text)

@router.message(F.text.startswith("/delmenu_"))
async def process_delmenu(message: Message):
    if not is_admin(message.from_user.id): return
    try:
        menu_id = int(message.text.split("_")[1])
        menus = await storage.get_menus()
        menus = [m for m in menus if m['id'] != menu_id]
        await storage.save_menus(menus)
        await message.answer(f"Menu {menu_id} deleted.")
    except:
        await message.answer("Invalid ID.")

