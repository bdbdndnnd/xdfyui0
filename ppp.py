import os
import threading
from flask import Flask
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

API_TOKEN = os.getenv("API_TOKEN")  # токен бота
GROUP_CHAT_ID = os.getenv("GROUP_CHAT_ID")  # ID или @username группы

# HTTP-сервер для Render (чтобы процесс не выключали)
app = Flask(__name__)

@app.route("/")
def home():
    return "Bot is running!"

def run_flask():
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Если вы ищете работу без вложений — напишите «🚀 Хочу попробовать»."
    )

# Сообщение "🚀 Хочу попробовать"
async def description(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "💼 Описание работы:\n\n"
        "1️⃣ Вы находите заказчика, который нуждается в отзывах.\n"
        "2️⃣ Вы публикуете заказы в нашем канале.\n"
        "3️⃣ Клиенты пишут вам, и вы объясняете им, как правильно написать отзыв.\n"
        "4️⃣ Вы назначаете цену за отзыв.\n\n"
        "💰 Пример:\n"
        "• Заказчик платит 100 ₽, исполнителю — 50 ₽.\n"
        "• Остальное — ваша прибыль.\n"
        "• 15% отдаёте нам как комиссию.\n\n"
        "📌 Можем прислать примеры заказов."
    )
    await update.message.reply_text(text)

# Пересылка всех остальных сообщений в группу
async def forward_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if GROUP_CHAT_ID:
        user = update.message.from_user
        text = f"Новая заявка:\n\nОт @{user.username or user.id}:\n{update.message.text}"
        await context.bot.send_message(chat_id=GROUP_CHAT_ID, text=text)

if __name__ == "__main__":
    threading.Thread(target=run_flask).start()

    app_bot = ApplicationBuilder().token(API_TOKEN).build()

    app_bot.add_handler(CommandHandler("start", start))
    app_bot.add_handler(MessageHandler(filters.Text("🚀 Хочу попробовать"), description))
    app_bot.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, forward_message))

    app_bot.run_polling()
