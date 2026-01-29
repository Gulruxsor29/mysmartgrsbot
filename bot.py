import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message
from openai import AsyncOpenAI
from dotenv import load_dotenv
import os

# .env fayldan o'qish
load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Agar kalitlar topilmasa xato chiqarish
if not TELEGRAM_TOKEN or not OPENAI_API_KEY:
    raise ValueError("TELEGRAM_TOKEN yoki OPENAI_API_KEY .env faylda topilmadi!")

# logging sozlash (xatolarni ko'rish uchun)
logging.basicConfig(level=logging.INFO)

# Bot va Dispatcher
bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher()

# OpenAI async client
client = AsyncOpenAI(api_key=OPENAI_API_KEY)

# /start buyrug'i
@dp.message(Command("start"))
async def start_handler(message: Message):
    await message.answer(
        "Salom! 👋\n"
        "Men ChatGPT (GPT-4o-mini) bilan ishlaydigan botman.\n"
        "Har qanday savol bersangiz – javob beraman 😊"
    )

# Barcha matnli xabarlarga javob
@dp.message()
async def chat_handler(message: Message):
    if not message.text:
        await message.answer("Iltimos, faqat matn yuboring.")
        return

    user_text = message.text.strip()

    # juda uzun bo'lsa qisqartirish (ixtiyoriy)
    if len(user_text) > 3000:
        user_text = user_text[:3000] + "..."

    try:
        # OpenAI ga so'rov
        response = await client.chat.completions.create(
            model="gpt-4o-mini",           # arzon va tez variant
            messages=[
                {"role": "system", "content": "Sen foydali, do'stona va qisqa javob beradigan yordamchisan."},
                {"role": "user", "content": user_text}
            ],
            temperature=0.7,               # 0.0–1.0 oralig'ida, 0.7 yaxshi muvozanat
            max_tokens=600,
        )

        ai_answer = response.choices[0].message.content.strip()
        await message.answer(ai_answer)

    except Exception as e:
        logging.error(f"Xato: {e}")
        await message.answer("Kechirasiz, hozir xatolik yuz berdi 😔\nKeyinroq qayta urinib ko'ring.")

# botni ishga tushirish
async def main():
    print("Bot ishga tushdi... @MySmartGRSBot")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
