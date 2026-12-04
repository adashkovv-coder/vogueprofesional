import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage

import config
import keyboards as kb

logging.basicConfig(level=logging.INFO)

class OrderStates(StatesGroup):
    choosing_format = State()
    choosing_speed = State()
    waiting_for_data = State()

bot = Bot(token=config.BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# Вспомогательная функция для получения кликабельной ссылки на пользователя
def get_user_link(user):
    if user.username:
        return f"@{user.username}"
    else:
        # Создает внутреннюю ссылку Telegram (работает, даже если нет юзернейма)
        return f"<a href='tg://user?id={user.id}'>{user.full_name}</a>"

@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        f"Приветик! Просьба ознакомиться с информацией тут - {config.LINK_INFO}\n\n"
        f"Далее ты можешь заказать свой персональный журнал. Что хочешь сделать?\n\n"
        f"Также наши отзывы: {config.LINK_REVIEWS}",
        reply_markup=kb.get_main_menu()
    )

@dp.callback_query(F.data == "start_order")
async def start_order(callback: CallbackQuery, state: FSMContext):
    await state.set_state(OrderStates.choosing_format)
    await callback.message.edit_text(
        "Отлично! Выбери формат журнала:\n\n"
        "Электронный — мы пришлем красивый PDF-файл, который можно распечатать где угодно.\n"
        "Печатный — мы сами распечатаем и отправим в ближайший к вам пункт выдачи Ozon.",
        reply_markup=kb.get_format_menu()
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("format_"))
async def choose_speed(callback: CallbackQuery, state: FSMContext):
    format_type = "Электронный" if callback.data == "format_pdf" else "Печатный"
    await state.update_data(format=format_type)
    await state.set_state(OrderStates.choosing_speed)
    
    is_print = format_type == "Печатный"
    if not is_print:
        text = "Вы выбрали электронный формат.\n\nВыберите срок, за который мы сделаем Ваш журнал:"
    else:
        text = "Вы выбрали печатный формат, который приедет в ваш ближайший Ozon.\n\nВыберите срок, за который мы сделаем Ваш журнал:"
        
    await callback.message.edit_text(text, reply_markup=kb.get_speed_menu(is_print))
    await callback.answer()

@dp.callback_query(F.data.startswith("speed_"))
async def show_templates_info(callback: CallbackQuery, state: FSMContext):
    speed = "Срочный" if callback.data == "speed_urgent" else "Стандартный"
    await state.update_data(speed=speed)
    
    text = (
        "Супер! Здесь ты можешь выбрать шаблоны для своего журнала:\n\n"
        f"{config.LINK_TEMPLATES}\n\n"
        "В канале выше есть как готовые шаблоны, так и поштучные шаблоны, их можно менять, добавлять и делать все на что хватит вашей фантазии.\n\n"
        "Как будем делать твой журнал?"
    )
    
    await callback.message.edit_text(text, reply_markup=kb.get_templates_menu())
    await callback.answer()

# --- ИСПРАВЛЕННАЯ ФУНКЦИЯ ---
@dp.callback_query(F.data == "tmpl_custom")
async def custom_template(callback: CallbackQuery, state: FSMContext):
    await state.set_state(OrderStates.waiting_for_data)
    
    text = (
        "Отлично! Мы соберем для тебя уникальный журнал.\n\n"
        "Пожалуйста, пришли в этот чат всю информацию, которую хочешь видеть в журнале (имена, тексты), "
        "а также ссылку на облако с фотографиями (Яндекс.Диск, Google Drive) или прикрепи сами фотографии.\n\n"
        "Когда все отправишь, напиши слово 'Готово'."
    )
    
    try:
        # Убираем кнопки у предыдущего сообщения (оно остается в чате, но без кнопок)
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass # Игнорируем ошибку, если сообщение уже нельзя изменить
        
    # Отправляем новое сообщение с инструкцией
    await callback.message.answer(text)
    
    await callback.answer()
# ---------------------------

@dp.message(OrderStates.waiting_for_data)
async def process_final_data(message: Message, state: FSMContext):
    user_data = await state.get_data()
    
    # Если клиент написал "Готово" (игнорируем регистр букв)
    if message.text and message.text.lower() == "готово":
        user_link = get_user_link(message.from_user)

        final_text = (
            f"<b>НОВАЯ ЗАЯВКА!</b>\n\n"
            f"Клиент: {user_link}\n"
            f"Формат: {user_data.get('format')}\n"
            f"Срок: {user_data.get('speed')}\n\n"
            f"Клиент написал 'Готово'. Все присланные им данные и фото пересланы выше."
        )
        
        # Отправляем админу с HTML-разметкой
        await bot.send_message(config.ADMIN_ID, final_text, parse_mode="HTML")
        
        await message.answer("Мы приняли ваш заказ! Скоро мы с тобой свяжемся, чтобы сделать для тебя самый лучший подарок 🤍")
        await state.clear()
    else:
        # Пересылаем данные админу
        try:
            await message.forward(config.ADMIN_ID)
        except Exception as e:
            print(f"Ошибка пересылки: {e}")
            await message.answer("Данные получены! Если вы всё отправили, напишите слово 'Готово'.")

@dp.callback_query(F.data == "call_designer")
async def call_designer(callback: CallbackQuery):
    user_link = get_user_link(callback.from_user)
    
    await callback.message.answer(
        "Наш дизайнер уже получил уведомление и свяжется с тобой в ближайшее время. Пожалуйста, подробно опиши, что ты хочешь."
    )
    
    await bot.send_message(
        config.ADMIN_ID, 
        f"Клиент {user_link} нажал 'Позвать дизайнера'!", 
        parse_mode="HTML"
    )
    await callback.answer()

@dp.callback_query(F.data == "back_to_main")
async def back_to_main(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("Главное меню:", reply_markup=kb.get_main_menu())
    await callback.answer()

@dp.callback_query(F.data == "back_to_format")
async def back_to_format(callback: CallbackQuery, state: FSMContext):
    await state.set_state(OrderStates.choosing_format)
    await callback.message.edit_text("Выбери формат журнала:", reply_markup=kb.get_format_menu())
    await callback.answer()

@dp.callback_query(F.data == "back_to_speed")
async def back_to_speed(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    is_print = data.get("format") == "Печатный"
    await state.set_state(OrderStates.choosing_speed)
    await callback.message.edit_text("Выберите срок:", reply_markup=kb.get_speed_menu(is_print))
    await callback.answer()

async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
