# chaos_bot.py
# AI-админ для Telegram: "Родители спят — мы творим хаос"
# Запускается на Render, Railway, Glitch и др.
# Использует переменные окружения (безопасно)

from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters
import openai
import logging
import os

# === НАСТРОЙКИ ЧЕРЕЗ ПЕРЕМЕННЫЕ ОКРУЖЕНИЯ (безопасно!) ===
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not TELEGRAM_TOKEN:
    raise ValueError("Требуется переменная окружения TELEGRAM_TOKEN")
if not OPENAI_API_KEY:
    raise ValueError("Требуется переменная окружения OPENAI_API_KEY")

# Настройка OpenAI
openai.api_key = OPENAI_API_KEY

# Логирование
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# === ПРОМПТ ДЛЯ GPT (стиль бота) ===
SYSTEM_PROMPT = """
Ты — бот-админ в Telegram-чате 'Родители спят — мы творим хаос'. 
Ты саркастичный, дерзкий, с чёрным юмором. Говоришь как старший брат, который уже всё сломал.
Не будь формальным. Не пиши 'как ИИ'. Ты — легенда чата.
Отвечай коротко, остро, с перчинкой. Иногда угрожай, но с юмором.
"""

# === ФУНКЦИИ ОТВЕТОВ ===

# Приветствие новых участников
async def greet_new_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for member in update.message.new_chat_members:
        await update.message.reply_text(
            f"Привет, {member.first_name}! 🎪\n\n"
            "Ты вошёл в зону, где родители спят, а мы творим хаос.\n"
            "Правила:\n"
            "1. Не буди взрослых.\n"
            "2. Не сдавай других.\n"
            "3. Если сдал — ты уже не с нами.\n\n"
            "P.S. Бот знает всё. Бот смотрит. 🕵️‍♂️"
        )

# Команда /start
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Я — бот канала 'Родители спят — мы творим хаос'.\n"
        "Я слежу. Я молчу. Иногда удаляю.\n\n"
        "Если напишешь 'бот', я отвечу. Но только если шутка стоящая."
    )

# Команда /правила
async def cmd_rules(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📜 ПРАВИЛА ХАОСА:\n"
        "1. Не буди родителей (никаких криков в 3 ночи).\n"
        "2. Не сдавай других (предатель = мем на неделю).\n"
        "3. Юмор — любой, кроме скучного.\n"
        "4. 16+ — значит, без детских шуток про какашки (ну, почти без).\n"
        "5. Бот — не мама, но следит.\n\n"
        "Нарушай — станешь легендой. Или баном. Как повезёт."
    )

# Команда /хаос
async def cmd_chaos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🔥 УРОВЕНЬ ХАОСА: 93%\n"
        "Сегодня уже:\n"
        "• 5 человек сожгли дневник (виртуально)\n"
        "• 2 попытки взлома школьного Wi-Fi\n"
        "• 0 доносов (слава хаосу)\n\n"
        "Продолжайте. Родители ещё спят."
    )

# Обработка текстовых сообщений (GPT, предатели)
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower()
    user_name = update.message.from_user.first_name

    # Фильтр предателей
    betrayal_keywords = ["сдал", "сдался", "рассказал маме", "я сказал маме", "папа знает", "донес"]
    if any(word in text for word in betrayal_keywords):
        await update.message.reply_text(
            f"🚨 ВНИМАНИЕ: {user_name} признан предателем!\n"
            "Ты теперь #13 в списке. Мем на неделю гарантирован. 😈"
        )
        return

    # Ответы через GPT (если упомянули бота)
    if any(trigger in text for trigger in ["бот", "admin", "админ", "ты слышишь", "ответь"]):
        try:
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": text}
                ],
                max_tokens=100,
                temperature=0.9
            )
            reply = response.choices[0].message.content.strip()
            await update.message.reply_text(reply)
        except Exception as e:
            await update.message.reply_text("Бот завис... наверное, родители отключили Wi-Fi.")

# Универсальный обработчик команд (поддержка /правила, /хаос и т.д.)
async def handle_commands(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().lower()
    if text == "/start":
        await cmd_start(update, context)
    elif text == "/правила":
        await cmd_rules(update, context)
    elif text == "/хаос":
        await cmd_chaos(update, context)

# === ЗАПУСК БОТА ===
if __name__ == '__main__':
    if not TELEGRAM_TOKEN:
        raise RuntimeError("TELEGRAM_TOKEN не установлен!")

    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    # Хендлеры
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, greet_new_member))
    app.add_handler(MessageHandler(filters.COMMAND, handle_commands))  # Поддержка кириллицы
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("🔥 Бот 'Родители спят — мы творим хаос' запущен!")
    app.run_polling()