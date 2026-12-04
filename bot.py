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
    choosing_action = State()
    choosing_format = State()
    choosing_speed = State()
    choosing_recipient = State()
    choosing_template = State()
    choosing_specific_template = State()
    waiting_for_data = State()

bot = Bot(token=config.BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        f"Приветик! Просьба ознакомиться с информацией тут - {config.LINK_INFO}\n\n"
        f"Далее ты можешь заказать свой персональный журнал. Что хочешь сделать?\n\n"
        f"Также наши отзывы: {config.LINK_REVIEWS}", # Отзывы добавил сюда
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
async def choose_recipient(callback: CallbackQuery, state: FSMContext):
    speed = "Срочный" if callback.data == "speed_urgent" else "Стандартный"
    await state.update_data(speed=speed)
    await state.set_state(OrderStates.choosing_recipient)
    await callback.message.edit_text(
        "Отличный выбор! Теперь скажи, для кого этот журнал?",
        reply_markup=kb.get_recipient_menu()
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("rec_"))
async def choose_template(callback: CallbackQuery, state: FSMContext):
    recipient_code = callback.data.replace("rec_", "")
    
    if recipient_code == "newyear":
        await callback.message.edit_text(
            "Новогодний журнал появится в продаже 07.12.2026. Следите за обновлениями!",
            reply_markup=kb.get_back_to_main()
        )
        await callback.answer()
        return

    mapping = {
        "mom": "Маме", "dad": "Папе", "friend_f": "Подруге", "friend_m": "Другу",
        "relationship": "Для отношений", "boyfriend": "Парню", "girlfriend": "Девушке"
    }
    recipient_name = mapping.get(recipient_code, "Неизвестно")
    await state.update_data(recipient=recipient_name, recipient_code=recipient_code)
    await state.set_state(OrderStates.choosing_template)
    
    # Отправляем PDF файлы (если они есть для этого получателя)
    # Здесь мы просто отправляем текстовое сообщение, а ссылки на PDF можно прикрепить позже
    text = (
        f"Отлично, дарим {recipient_name}!\n\n"
        f"В файлах выше ты можешь посмотреть примеры наших готовых шаблонов.\n\n"
        f"Либо ты можешь собрать свой персональный журнал из поштучных шаблонов тут - {config.LINK_TEMPLATES}\n\n"
        f"Также, если ты хочешь больше страничек, можно взять один из готовых шаблонов и добавить к ним поштучные. Важно: для печати можно взять 8, 12, 16, 20, 24 странички и так далее, обложка и конец включительно.\n\n"
        f"Либо можно заменить несколько страничек из готового на поштучные и так далее. Если у вас есть вопрос, на который вы не нашли ответ, нажмите кнопку 'Позвать дизайнера'.\n\n"
        f"Как будем делать твой журнал?"
    )
    await callback.message.edit_text(text, reply_markup=kb.get_template_choice_menu())
    await callback.answer()

@dp.callback_query(F.data == "tmpl_ready")
async def select_specific_template(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    recipient_code = data.get("recipient_code")
    
    # Проверяем, есть ли готовые шаблоны для этого получателя
    if recipient_code in ["mom", "friend_f", "dad", "boyfriend"]:
        await callback.message.edit_text(
            "Ты выбрал(а) готовый шаблон. Уточни, какой именно тебе понравился:",
            reply_markup=kb.get_specific_template_menu(recipient_code)
        )
    else:
        await callback.message.edit_text(
            f"Для этой категории мы можем собрать поштучный шаблон тут - {config.LINK_TEMPLATES}",
            reply_markup=kb.get_back_to_main()
        )
    await callback.answer()

@dp.callback_query(F.data.startswith("tmpl_") & ~F.data.in_({"tmpl_ready", "tmpl_custom"}))
async def ask_for_data(callback: CallbackQuery, state: FSMContext):
    template_key = callback.data.replace("tmpl_", "")
    
    # Получаем список информации для выбранного шаблона
    template_text = config.TEMPLATE_LISTS.get(template_key, "Информация для этого шаблона уточняется.")
    
    await state.update_data(template_name=template_key)
    await state.set_state(OrderStates.waiting_for_data)
    
    text = f"Супер! {template_text}\n\nКогда все отправишь, напиши слово 'Готово'."
    
    # Опционально: здесь можно отправить сам PDF-файл
    # pdf_url = config.PDF_TEMPLATES.get(template_key)
    # if pdf_url:
    #     await callback.message.answer_document(document=pdf_url)
        
    await callback.message.edit_text(text)
    await callback.answer()

@dp.callback_query(F.data == "tmpl_custom")
async def custom_template(callback: CallbackQuery, state: FSMContext):
    await state.update_data(template_name="Персональный")
    await state.set_state(OrderStates.waiting_for_data)
    await callback.message.edit_text(
        f"Супер! Мы соберем для тебя уникальный журнал.\n\n"
        f"Вот тут ты можешь выбрать странички, которые тебе понравятся (нужно выбрать обложку и конец, также для печати нужно 8, 12, 16, 20, 24 странички и так далее):\n"
        f"{config.LINK_TEMPLATES}\n\n"
        f"Когда все отправишь, напиши слово 'Готово'."
    )
    await callback.answer()

@dp.message(OrderStates.waiting_for_data)
async def process_final_data(message: Message, state: FSMContext):
    user_data = await state.get_data()
    
    if message.text and message.text.lower() == "готово":
        final_text = (
            f"НОВАЯ ЗАЯВКА!\n\n"
            f"Клиент: {message.from_user.full_name} (@{message.from_user.username})\n"
            f"Формат: {user_data.get('format')}\n"
            f"Срок: {user_data.get('speed')}\n"
            f"Для кого: {user_data.get('recipient')}\n"
            f"Шаблон: {user_data.get('template_name')}\n\n"
            f"ДАННЫЕ ОТ КЛИЕНТА:\n"
            f"{message.text}" 
        )
        await bot.send_message(config.ADMIN_ID, final_text)
        await message.answer("Мы приняли ваш заказ! Скоро мы с тобой свяжемся, чтобы сделать для тебя самый лучший подарок 🤍")
        await state.clear()
    else:
        await message.answer("Данные получены! Если вы всё отправили, напишите слово 'Готово'.")

@dp.callback_query(F.data == "call_designer")
async def call_designer(callback: CallbackQuery):
    await callback.message.answer(
        "Наш дизайнер уже получил уведомление и свяжется с тобой в ближайшее время. Пожалуйста, подробно опиши, что ты хочешь."
    )
    await bot.send_message(config.ADMIN_ID, f"Клиент {callback.from_user.full_name} нажал 'Позвать дизайнера'!")
    await callback.answer()

# Обработчики "Назад" (чтобы не запутаться)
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

@dp.callback_query(F.data == "back_to_recipient")
async def back_to_recipient(callback: CallbackQuery, state: FSMContext):
    await state.set_state(OrderStates.choosing_recipient)
    await callback.message.edit_text("Для кого журнал?", reply_markup=kb.get_recipient_menu())
    await callback.answer()

@dp.callback_query(F.data == "back_to_template_choice")
async def back_to_template_choice(callback: CallbackQuery, state: FSMContext):
    await state.set_state(OrderStates.choosing_template)
    await callback.message.edit_text("Как будем делать журнал?", reply_markup=kb.get_template_choice_menu())
    await callback.answer()

async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
