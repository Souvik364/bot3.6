from aiogram.fsm.state import State, StatesGroup

class UserStates(StatesGroup):
    waiting_for_language = State()
    
    # Payment Flow
    selecting_plan = State()
    waiting_for_screenshot = State()
    
    # Post-Payment Email Flow
    waiting_for_email = State()
    
    # Support
    waiting_for_support_message = State()
