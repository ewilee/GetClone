import os
import asyncio
import json
import re
from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from aiogram.filters import CommandStart, Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

BOT_TOKEN = os.getenv("BOT_TOKEN", "9118093558:AAEHVTemIKE9U8VW91DuMgla1n8o_LPxLKs")
ADMIN_ID = int(os.getenv("ADMIN_ID", "5226315391"))
DOMAIN = os.getenv("RAILWAY_PUBLIC_DOMAIN", "localhost")

bot = Bot(BOT_TOKEN)
dp = Dispatcher()

offers = {} # Наша база офферов

class AddOffer(StatesGroup):
    link = State()

# --- БОТ ---
@dp.message(CommandStart())
async def start(m: Message):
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
    await c.message.answer("Скинь ссылку на NFT (например https://t.me/nft/MadPumpkin-2148):")
    await c.answer()

@dp.message(AddOffer.link)
async def add_offer(m: Message, state: FSMContext):
    link = m.text.strip()
    # Парсим ссылку, чтобы достать название (MadPumpkin-2148)
    match = re.search(r'nft/([a-zA-Z0-9_\-]+)', link)
    if match:
        raw_name = match.group(1)
        # Делаем красивое имя (Mad Pumpkin #2148)
        name = raw_name.replace('-', ' #').replace('_', ' ')
        name = re.sub(r'(?<!^)(?=[A-Z])', ' ', name)
        
        # Генерируем прямую ссылку на картинку
        img_url = f"https://nft.fragment.com/gift/{raw_name.lower()}.webp"
        
        offers[raw_name] = {
            "id": raw_name,
            "name": name,
            "collection": "Gift",
            "price": "15.5",
            "img": img_url
        }
        
        await state.clear()
        await m.answer(f"✅ Добавлен оффер: {name}\n\nТеперь жми /start и проверяй витрину. Ссылка для жертвы: `https://{DOMAIN}/app?gift={raw_name}`", parse_mode="Markdown")
    else:
        await m.answer("❌ Неверная ссылка. Она должна быть вида https://t.me/nft/MadPumpkin-2148")

# --- API ДЛЯ САЙТА ---
async def get_offers_api(request):
    return web.json_response(list(offers.values()))

async def app_page(request):
    with open("index.html", "r", encoding="utf-8") as f:
        html = f.read()
    return web.Response(text=html, content_type='text/html')

# --- ЗАПУСК ---
async def main():
    app = web.Application()
    app.router.add_get("/app", app_page)
    app.router.add_get("/api/offers", get_offers_api)
    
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