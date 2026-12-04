from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def get_main_menu():
    kb = [
        [InlineKeyboardButton(text="Начать заказ", callback_data="start_order")],
        [InlineKeyboardButton(text="Позвать дизайнера", callback_data="call_designer")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

def get_format_menu():
    kb = [
        [InlineKeyboardButton(text="Электронная версия (PDF)", callback_data="format_pdf")],
        [InlineKeyboardButton(text="Печатная версия", callback_data="format_print")],
        [InlineKeyboardButton(text="Назад", callback_data="back_to_main")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

def get_speed_menu(is_print=False):
    kb = []
    if not is_print:
        kb.append([InlineKeyboardButton(text="Стандарт (от 3 до 6 дней)", callback_data="speed_standard")])
    else:
        kb.append([InlineKeyboardButton(text="Стандарт (дизайн 3-6 дней, доставка 5-20 дней)", callback_data="speed_standard")])
    kb.append([InlineKeyboardButton(text="Срочно (сегодня, +800 руб.)", callback_data="speed_urgent")])
    kb.append([InlineKeyboardButton(text="Назад", callback_data="back_to_format")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

# Меню, которое появляется сразу после выбора срока
def get_templates_menu():
    kb = [
        [InlineKeyboardButton(text="Собрать свой персональный", callback_data="tmpl_custom")],
        [InlineKeyboardButton(text="Позвать дизайнера", callback_data="call_designer")],
        [InlineKeyboardButton(text="Назад", callback_data="back_to_speed")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

def get_back_to_main():
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="В главное меню", callback_data="back_to_main")]])
