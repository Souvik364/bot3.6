from aiogram.fsm.state import State, StatesGroup

class AdminStates(StatesGroup):
    waiting_for_reply_message = State()
    waiting_for_broadcast_message = State()
    
    # Menu Management
    waiting_for_menu_name = State()
    waiting_for_menu_content = State()
