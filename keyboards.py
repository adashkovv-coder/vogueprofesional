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

# ВАЖНО: Эта функция теперь называется иначе, чтобы бот не смог случайно вызвать старую
def get_speed_menu_electro():
    kb = [
        [InlineKeyboardButton(text="Стандарт (от 3 до 6 дней)", callback_data="speed_standard")],
        [InlineKeyboardButton(text="Срочно (сегодня, +800 руб.)", callback_data="speed_urgent")],
        [InlineKeyboardButton(text="Назад", callback_data="back_to_format")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)
