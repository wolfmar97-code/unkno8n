
import os
import random
import logging
from collections import Counter
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(level=logging.INFO)

activity = Counter()
MIN_MESSAGES = 5

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я unkno8n 🧸\n"
        "Пиши сообщения, участвуй в активности группы!\n"
        "Победителя выбирает случайно администратор."
    )

async def count_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user and not user.is_bot:
        activity[user.id] += 1

async def draw(update: Update, context: ContextTypes.DEFAULT_TYPE):
    member = await update.effective_chat.get_member(
        update.effective_user.id
    )
    if member.status not in ("administrator", "creator"):
        await update.message.reply_text("Команда доступна только админам.")
        return

    eligible = [
        uid for uid, count in activity.items()
        if count >= MIN_MESSAGES
    ]

    if not eligible:
        await update.message.reply_text(
            "Пока нет участников с 5 сообщениями."
        )
        return

    winner = random.SystemRandom().choice(eligible)
    await update.message.reply_text(
        f"🎉 РОЗЫГРЫШ МИШКИ 🧸\n\n"
        f"Победитель: ID {winner}\n"
        f"Поздравляем! ❤️"
    )

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        f"Активных участников: "
        f"{sum(1 for n in activity.values() if n >= MIN_MESSAGES)}"
    )

def main():
    token = os.environ["BOT_TOKEN"]
    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("draw", draw))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, count_message)
    )

    app.run_polling()

if __name__ == "__main__":
    main()
