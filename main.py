import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from openai import OpenAI

# Загружаем .env
load_dotenv()

# Получаем токены
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Проверка токенов
if not TELEGRAM_TOKEN:
    raise RuntimeError("TELEGRAM_BOT_TOKEN not found in .env")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY not found in .env")

# Клиент OpenAI
client = OpenAI(api_key=OPENAI_API_KEY)

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hello!\n\n"
        "I can generate images using AI.\n\n"
        "Use command:\n"
        "/image description"
    )

# /image
import asyncio

async def image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    prompt = " ".join(context.args)

    if not prompt:
        await update.message.reply_text("Please provide a description after /image")
        return

    await update.message.reply_text("Generating image...")

    try:
        # Запускаем блокирующий OpenAI вызов в отдельном потоке
        result = await asyncio.to_thread(
            client.images.generate,
            model="gpt-image-1",
            prompt=prompt,
            size="1024x1024"
        )

        image_url = result.data[0].url

        await update.message.reply_photo(
            photo=image_url,
            caption=prompt
        )

    except Exception as e:
        await update.message.reply_text(f"Error: {e}")


# Запуск бота
def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("image", image))

    print("Bot started")
    app.run_polling()

if __name__ == "__main__":
    main()


