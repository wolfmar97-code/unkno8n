
import os
import random
import logging
from html import escape

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(level=logging.INFO)

TOKEN = os.environ["BOT_TOKEN"]

# Отдельный счётчик для каждой группы
rounds = {}

WIN_MESSAGE = (
    "🎉🐻 <b>ПОЗДРАВЛЯЕМ, {winner}!</b> 🐻🎉\n\n"
    "🏆 УДАЧА НА ТВОЕЙ СТОРОНЕ!\n\n"
    "🎁 Ты выиграл <b>Мишку от @nixonn3</b> ❤️\n\n"
    "👑 Наслаждайся победой!\n\n"
    "🔥 <b>unkno8n — удача выбирает тебя!</b>"
)


async def count_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    if not update.effective_user or not update.effective_chat:
        return

    user = update.effective_user
    chat = update.effective_chat

    if user.is_bot:
        return

    if chat.type not in ("group", "supergroup"):
        return

    chat_id = chat.id

    if chat_id not in rounds:
        rounds[chat_id] = {
            "count": 0,
            "target": random.randint(17, 30),
            "users": {}
        }

    current = rounds[chat_id]
    current["count"] += 1
    current["users"][user.id] = user.full_name

    if current["count"] >= current["target"]:
        winner_id = random.choice(list(current["users"].keys()))
        winner_name = escape(current["users"][winner_id])

        winner_link = (
            f'<a href="tg://user?id={winner_id}">'
            f'{winner_name}</a>'
        )

        await context.bot.send_message(
            chat_id=chat_id,
            text=WIN_MESSAGE.format(winner=winner_link),
            parse_mode=ParseMode.HTML
        )

        # Новый раунд начинается молча
        rounds[chat_id] = {
            "count": 0,
            "target": random.randint(17, 30),
            "users": {}
        }


async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    await update.message.reply_text(
        "Привет! Я unkno8n 🐻\n"
        "Я автоматически выбираю активных участников!"
    )


async def stats(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    chat_id = update.effective_chat.id
    current = rounds.get(chat_id)

    count = current["count"] if current else 0

    await update.message.reply_text(
        f"Сообщений в текущем раунде: {count}"
    )


def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stats", stats))

    app.add_handler(
        MessageHandler(
            filters.ALL & ~filters.COMMAND,
            count_message
        )
    )

    port = int(os.environ.get("PORT", "10000"))
    url = os.environ["RENDER_EXTERNAL_URL"]

    app.run_webhook(
        listen="0.0.0.0",
        port=port,
        url_path=TOKEN,
        webhook_url=f"{url}/{TOKEN}",
    )


if __name__ == "__main__":
    main()
  
