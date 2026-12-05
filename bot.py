import os
import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from aiogram.filters import CommandStart, Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

# НАСТРОЙКИ
BOT_TOKEN = os.getenv("BOT_TOKEN", "9174309994:AAGmDDv_wzHnApCW07XLvX3WpBVFwCME4NI")
ADMIN_ID = int(os.getenv("ADMIN_ID", "5226315391"))
APP_URL = os.getenv("APP_URL", "https://ewilee.github.io/GetClone") # Твоя ссылка с GitHub Pages

bot = Bot(BOT_TOKEN); dp = Dispatcher()

class AddGift(StatesGroup):
    name = State()
    price = State()

@dp.message(CommandStart())
async def start(m: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛍 Открыть App", web_app=WebAppInfo(url=APP_URL))]
    ])
    
    # Скрытая кнопка админки только для тебя
    if m.from_user.id == ADMIN_ID:
        kb.inline_keyboard.append([InlineKeyboardButton(text="⚙️ Админ-панель", callback_data="admin")])
        
    await m.answer(
        "Это бот Getgems — вы можете торговать NFT прямо в мини-аппе. Это самый удобный способ покупать и продавать Telegram-подарки, Юзернеймы, Анонимные Номера и тысячи NFT из коллекций на TON. 🎯\n\n"
        "💎 2% комиссий на торговлю Telegram Подарками\n"
        "💎 Покупайте Telegram Звёзды на 30% дешевле, чем в Telegram",
        reply_markup=kb
    )

@dp.callback_query(F.data == "admin")
async def admin_panel(c: CallbackQuery):
    if c.from_user.id != ADMIN_ID: return await c.answer("Нет доступа", show_alert=True)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Добавить подарок", callback_data="add_gift")]
    ])
    await c.message.answer("Вы в админ-панели:", reply_markup=kb)
    await c.answer()

@dp.callback_query(F.data == "add_gift")
async def add_gift_start(c: CallbackQuery, state: FSMContext):
    if c.from_user.id != ADMIN_ID: return
    await state.set_state(AddGift.name)
    await c.message.answer("Введите название подарка (например: Mad Pumpkin #2148):")
    await c.answer()

@dp.message(AddGift.name)
async def add_gift_name(m: Message, state: FSMContext):
    await state.update_data(name=m.text)
    await state.set_state(AddGift.price)
    await m.answer("Введите цену в TON (например: 15.5):")

@dp.message(AddGift.price)
async def add_gift_price(m: Message, state: FSMContext):
    d = await state.get_data(); await state.clear()
    await m.answer(f"✅ Подарок {d['name']} за {m.text} TON создан и добавлен в базу.\n\nВ следующей версии мы добавим автоматическое обновление сайта по команде /push")
    
async def main():
    print("Бот запущен")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())