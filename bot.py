import os
import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from aiogram.filters import CommandStart
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

BOT_TOKEN = os.getenv("BOT_TOKEN", "9118093558:AAEHVTemIKE9U8VW91DuMgla1n8o_LPxLKs")
APP_URL = os.getenv("APP_URL", "https://ewilee.github.io/GetClone") 
ADMIN_ID = int(os.getenv("ADMIN_ID", "5226315391"))

bot = Bot(BOT_TOKEN); dp = Dispatcher()

class AddGift(StatesGroup):
    name = State()
    price = State()

@dp.message(CommandStart())
async def start(m: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛍 Открыть App", web_app=WebAppInfo(url=APP_URL))]
    ])
    
    if m.from_user.id == ADMIN_ID:
        kb.inline_keyboard.append([InlineKeyboardButton(text="⚙️ Админ-панель", callback_data="admin")])
        
    await m.answer(
        "Это бот Getgems — вы можете торговать NFT прямо в мини-аппе.\n\n"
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
    await c.message.answer("Админ-панель:", reply_markup=kb)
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
    # В демо-версии мы просто подтверждаем создание
    await m.answer(f"✅ Подарок {d['name']} за {m.text} TON создан.\n\nПримечание: для отображения на сайте нужно вручную добавить в HTML (пока что).", reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Главное меню", callback_data="menu")]]))

@dp.callback_query(F.data == "menu")
async def back_to_menu(c: CallbackQuery):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛍 Открыть App", web_app=WebAppInfo(url=APP_URL))]
    ])
    if c.from_user.id == ADMIN_ID:
        kb.inline_keyboard.append([InlineKeyboardButton(text="⚙️ Админ-панель", callback_data="admin")])
    await c.message.answer("Главное меню:", reply_markup=kb)
    await c.answer()

async def main():
    print("Бот запущен")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())