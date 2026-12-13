import os
import uuid
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from aiogram import Bot, Dispatcher, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo, MenuButtonWebApp
from aiogram.filters import Command
import uvicorn

# ТВОЙ ТОКЕН
BOT_TOKEN = "9181833763:AAHPu7sGzrFONF1UWOyV7WETaYERrNYtkKQ"
RENDER_URL = "https://твой-сайт.onrender.com" # Сюда вставишь ссылку от Render
MY_USERNAME = "vikysikslasysjik"

app = FastAPI()
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
offers_db = {}

@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    await bot.set_chat_menu_button(
        chat_id=message.chat.id,
        menu_button=MenuButtonWebApp(text="Создать оффер", web_app=WebAppInfo(url=RENDER_URL))
    )
    await message.answer(
        "Добро пожаловать!",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Запустить", web_app=WebAppInfo(url=RENDER_URL))]
        ])
    )

@dp.message(lambda msg: msg.text and msg.text.startswith("GO-"))
async def handle_offer_command(message: types.Message):
    hash_code = message.text.strip()
    if hash_code in offers_db:
        offer = offers_db[hash_code]
        bot_me = await bot.get_me()
        text = (
            f"С помощью @{bot_me.username}\n"
            f"<a href='https://t.me/{MY_USERNAME}'>@{MY_USERNAME}</a> предлагает {offer['amount']} звезд за подарок <a href='{offer['nft_link']}'>Berry Box</a>.\n\n"
            f"Предложение актуально еще 23ч 59м."
        )
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Принять", url=f"{RENDER_URL}/accept/{hash_code}")]
        ])
        await message.answer(text, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=False)
    else:
        await message.answer("❌ Оффер не найден.")

@app.get("/", response_class=HTMLResponse)
async def get_index():
    with open("index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.post("/api/create_offer")
async def create_offer(request: Request):
    data = await request.json()
    hash_code = f"GO-{uuid.uuid4().hex[:10].upper()}"
    offers_db[hash_code] = {
        "amount": data.get("amount"),
        "nft_link": data.get("nft_link"),
    }
    bot_me = await bot.get_me()
    return {"hash": hash_code, "bot_username": bot_me.username}

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)