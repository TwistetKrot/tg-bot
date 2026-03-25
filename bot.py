from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters, ContextTypes

TOKEN = "8687656747:AAGoJUEOSmX9D5qO4YFP-hHMme0hSN9ZkxY"

saved_message = None
sending_enabled = False
groups = {}

WELCOME_TEXT = "👋 Добро пожаловать! 🤖Это AutoPost bot🤖\n\n🤝Купить бота по низкой цене можно у @Tw1stett🤝"
WELCOME_IMAGE = "https://neiros.ru/images/eac4255f7c37d848ac5cda7737116ab3.png"

INFO_TEXT = "👋 Добро пожаловать! 🤖Это AutoPost bot🤖\n\n🤝Купить бота по низкой цене можно у @Tw1stett🤝"
INFO_IMAGE = "https://neiros.ru/images/eac4255f7c37d848ac5cda7737116ab3.png"

start_keyboard = [["▶️ Start"]]
start_markup = ReplyKeyboardMarkup(start_keyboard, resize_keyboard=True)

main_keyboard = [["🛑 Стоп", "📋 Группы", "ℹ️ Информация"]]
main_markup = ReplyKeyboardMarkup(main_keyboard, resize_keyboard=True)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Нажмите Start чтобы начать",
        reply_markup=start_markup
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global saved_message, sending_enabled, groups

    chat = update.message.chat
    chat_id = chat.id
    text = update.message.text

    if chat.type in ["group", "supergroup"]:
        groups[chat_id] = chat.title

    if update.message.left_chat_member:
        if update.message.left_chat_member.id == context.bot.id:
            if chat_id in groups:
                del groups[chat_id]

    # кнопка START
    if text == "▶️ Старст":
        await context.bot.send_photo(
            chat_id=chat_id,
            photo=WELCOME_IMAGE,
            caption=WELCOME_TEXT,
            reply_markup=main_markup
        )
        return

    # кнопка STOP
    if text == "🛑 Стоп":
        sending_enabled = False
        await update.message.reply_text(
            "⛔ Рассылка остановлена",
            reply_markup=main_markup
        )
        return

    # кнопка GROUPS
    if text == "📋 Группы":
        if len(groups) == 0:
            await update.message.reply_text("Группы не добавлены", reply_markup=main_markup)
            return

        group_list = "\n".join([f"{name} ({gid})" for gid, name in groups.items()])

        await update.message.reply_text(
            f"📊 Подключенные группы:\n\n{group_list}",
            reply_markup=main_markup
        )
        return

    # кнопка INFO
    if text == "ℹ️ Информация":
        await context.bot.send_photo(
            chat_id=chat_id,
            photo=INFO_IMAGE,
            caption=INFO_TEXT
        )
        return

    # новый пост из лички
    if chat.type == "private":
        saved_message = update.message
        sending_enabled = True

        await update.message.reply_text(
            f"✅ Пост сохранён\nРассылка началась\nГруппы: {len(groups)}",
            reply_markup=main_markup
        )

        for group_id in groups:
            try:
                await context.bot.copy_message(
                    chat_id=group_id,
                    from_chat_id=saved_message.chat_id,
                    message_id=saved_message.message_id
                )
            except:
                pass


async def send_post(context: ContextTypes.DEFAULT_TYPE):
    global saved_message, sending_enabled

    if saved_message and sending_enabled:
        for group_id in groups:
            try:
                await context.bot.copy_message(
                    chat_id=group_id,
                    from_chat_id=saved_message.chat_id,
                    message_id=saved_message.message_id
                )
            except:
                pass


def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.ALL, handle_message))

    app.job_queue.run_repeating(send_post, interval=3600, first=3600)

    print("Бот запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()