import os
import re
import asyncio
import json
from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from aiogram.filters import CommandStart, Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

BOT_TOKEN = os.getenv("BOT_TOKEN", "9118093558:AAEHVTemIKE9U8VW91DuMgla1n8o_LPxLKs")
ADMIN_ID = int(os.getenv("ADMIN_ID", "5226315391"))
# Railway сам выдаст тебе домен. Мы его используем для Mini App
DOMAIN = os.getenv("RAILWAY_PUBLIC_DOMAIN", "localhost")

bot = Bot(BOT_TOKEN)
dp = Dispatcher()

# Наша "база данных" подарков в памяти
offers = {}

class AddOffer(StatesGroup):
    link = State()

# ---- БОТ ----
@dp.message(CommandStart())
async def start(m: Message):
    # Ссылка на мини-апп (наш же сервер)
    web_app_url = f"https://{DOMAIN}/app"
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛍 Открыть App", web_app=WebAppInfo(url=web_app_url))]
    ])
    
    if m.from_user.id == ADMIN_ID:
        kb.inline_keyboard.append([InlineKeyboardButton(text="⚙️ Админ-панель", callback_data="admin")])
        
    await m.answer("Добро пожаловать в маркет GetGems!", reply_markup=kb)

@dp.callback_query(F.data == "admin")
async def admin(c: CallbackQuery, state: FSMContext):
    if c.from_user.id != ADMIN_ID: return
    await state.set_state(AddOffer.link)
    await c.message.answer("Скинь ссылку на NFT из маркета (например https://t.me/nft/MadPumpkin-2148):")
    await c.answer()

@dp.message(AddOffer.link)
async def add_offer(m: Message, state: FSMContext):
    link = m.text.strip()
    # Пытаемся вытащить имя из ссылки (MadPumpkin-2148)
    match = re.search(r'nft/([a-zA-Z0-9_\-]+)', link)
    if match:
        name = match.group(1).replace('-', ' #').replace('_', ' ')
        # Красивый формат (Mad Pumpkin #2148)
        name = re.sub(r'(?<!^)(?=[A-Z])', ' ', name)
    else:
        name = "Telegram Gift"

    # Генерируем ссылку на картинку через официальный API Fragment
    img_url = f"https://nft.fragment.com/gift/{name.replace(' ', '').lower().replace('#','-')}.webp"

    offers[name] = {
        "name": name,
        "price": "15.5", # Пока ставим фикс цену
        "img": img_url
    }
    
    await state.clear()
    await m.answer(f"✅ Добавлен подарок: {name}. Проверь Mini App.")

# ---- API ДЛЯ HTML (МИНИ-АПП) ----
async def get_offers_api(request):
    # Отдаем список офферов в формате JSON
    return web.json_response(list(offers.values()))

async def app_page(request):
    # Отдаем сам HTML
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()
    return web.Response(text=html, content_type='text/html')

# ---- ЗАПУСК ----
async def main():
    app = web.Application()
    app.router.add_get("/app", app_page)
    app.router.add_get("/api/offers", get_offers_api)
    
    # Настройка вебхука для Telegram
    webhook = SimpleRequestHandler(dispatcher=dp, bot=bot)
    webhook.register(app, path="/webhook")
    
    await bot.set_webhook(url=f"https://{DOMAIN}/webhook")
    
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", int(os.getenv("PORT", 8080)))
    await site.start()
    print("Сервер запущен")
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())