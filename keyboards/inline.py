from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def get_language_keyboard():
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="English", callback_data="lang_en")
    keyboard.button(text="हिंदी", callback_data="lang_hi")
    keyboard.button(text="বাংলা", callback_data="lang_bn")
    return keyboard.as_markup()

def get_main_menu(user_lang, dynamic_menus=None):
    if dynamic_menus is None:
        dynamic_menus = []
    
    keyboard = InlineKeyboardBuilder()
    # Basic items
    # We need a way to get text based on lang. 
    # Since keyboards are usually constructed in handlers where we have access to `_`,
    # we can pass the translated text or the `_` function.
    # But `locales` module can be imported here too.
    
    from data.locales import get_text
    def _(key): return get_text(user_lang, key)

    keyboard.button(text=_("subscribe"), callback_data="subscribe")
    keyboard.button(text=_("profile"), callback_data="profile")
    keyboard.button(text=_("support"), callback_data="support")
    keyboard.button(text=_("about"), callback_data="about")
    
    # Dynamic menus
    for menu in dynamic_menus:
        keyboard.button(text=menu['name'], callback_data=f"menu_{menu['id']}")

    keyboard.adjust(2)
    return keyboard.as_markup()

def get_payment_plans(user_lang):
    from data.locales import get_text
    def _(key): return get_text(user_lang, key)

    keyboard = InlineKeyboardBuilder()
    keyboard.button(text=_("plan_1m"), callback_data="plan_1m")
    keyboard.button(text=_("plan_3m"), callback_data="plan_3m")
    keyboard.button(text=_("plan_6m"), callback_data="plan_6m")
    keyboard.button(text=_("cancel"), callback_data="cancel_payment")
    keyboard.adjust(1)
    return keyboard.as_markup()

def get_admin_approval_keyboard(user_id, plan):
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text="✅ Approve", callback_data=f"approve_{user_id}_{plan}")
    keyboard.button(text="❌ Reject", callback_data=f"reject_{user_id}")
    return keyboard.as_markup()

def get_cancel_keyboard(user_lang):
    from data.locales import get_text
    def _(key): return get_text(user_lang, key)
    
    keyboard = InlineKeyboardBuilder()
    keyboard.button(text=_("cancel"), callback_data="cancel")
    return keyboard.as_markup()
