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

def get_recipient_menu():
    kb = [
        [InlineKeyboardButton(text="Маме", callback_data="rec_mom"), InlineKeyboardButton(text="Папе", callback_data="rec_dad")],
        [InlineKeyboardButton(text="Подруге", callback_data="rec_friend_f"), InlineKeyboardButton(text="Другу", callback_data="rec_friend_m")],
        [InlineKeyboardButton(text="Для отношений", callback_data="rec_relationship"), InlineKeyboardButton(text="Парню", callback_data="rec_boyfriend")],
        [InlineKeyboardButton(text="Девушке", callback_data="rec_girlfriend"), InlineKeyboardButton(text="Новогодний журнал", callback_data="rec_newyear")],
        [InlineKeyboardButton(text="Назад", callback_data="back_to_speed")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

def get_template_choice_menu():
    kb = [
        [InlineKeyboardButton(text="Выбрать из готовых", callback_data="tmpl_ready")],
        [InlineKeyboardButton(text="Собрать свой персональный", callback_data="tmpl_custom")],
        [InlineKeyboardButton(text="Позвать дизайнера", callback_data="call_designer")],
        [InlineKeyboardButton(text="Назад", callback_data="back_to_recipient")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)

# Меню выбора конкретного шаблона (например, для мамы)
def get_specific_template_menu(recipient):
    kb = []
    if recipient == "mom":
        kb.append([InlineKeyboardButton(text="Шаблон Мама 1", callback_data="tmpl_mom_1")])
        kb.append([InlineKeyboardButton(text="Шаблон Мама 2", callback_data="tmpl_mom_2")])
    elif recipient == "friend_f":
        kb.append([InlineKeyboardButton(text="Шаблон Подруга 1", callback_data="tmpl_friend_f_1")])
        kb.append([InlineKeyboardButton(text="Шаблон Подруга 2", callback_data="tmpl_friend_f_2")])
        kb.append([InlineKeyboardButton(text="Шаблон Подруга 3", callback_data="tmpl_friend_f_3")])
        kb.append([InlineKeyboardButton(text="Шаблон Подруга 4", callback_data="tmpl_friend_f_4")])
    elif recipient == "dad":
        kb.append([InlineKeyboardButton(text="Шаблон Папа 1", callback_data="tmpl_dad_1")])
    elif recipient == "boyfriend":
        kb.append([InlineKeyboardButton(text="Шаблон Парень 1", callback_data="tmpl_boyfriend_1")])
    
    kb.append([InlineKeyboardButton(text="Назад", callback_data="back_to_template_choice")])
    return InlineKeyboardMarkup(inline_keyboard=kb)

def get_back_to_main():
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="В главное меню", callback_data="back_to_main")]])
