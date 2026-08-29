import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from agent.agent_config import Config
from agent.agent_core import CommercialAgent

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Создаём папки
Config.init_dirs()

# Создаём агента
agent = CommercialAgent()

# Хранилище сессий
user_sessions = {}

# ============ ОБРАБОТЧИКИ ============

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_sessions[user_id] = {"files": []}
    await update.message.reply_text(
        "👋 Привет! Я ИИ-агент по коммерческой документации.\n\n"
        "📤 Загрузи мне файлы (PDF, DOCX, TXT) и напиши запрос.\n"
        "Я проанализирую документы и сгенерирую КП.\n\n"
        "Пример: 'Найди поставщиков и сделай КП'"
    )

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id not in user_sessions:
        user_sessions[user_id] = {"files": []}
    
    doc = update.message.document
    ext = os.path.splitext(doc.file_name)[1].lower()
    
    if ext not in ['.pdf', '.docx', '.txt']:
        await update.message.reply_text(f"❌ Формат {ext} не поддерживается")
        return
    
    file = await doc.get_file()
    file_path = f"{Config.DOWNLOADS_DIR}/{user_id}_{doc.file_name}"
    await file.download_to_drive(file_path)
    
    user_sessions[user_id]["files"].append(file_path)
    
    await update.message.reply_text(
        f"✅ Файл '{doc.file_name}' загружен.\n"
        f"📁 Всего: {len(user_sessions[user_id]['files'])} файлов."
    )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    session = user_sessions.get(user_id, {})
    files = session.get("files", [])
    
    if not files:
        await update.message.reply_text("⚠️ Сначала загрузи файлы!")
        return
    
    await update.message.reply_text("🔄 Обрабатываю... Подожди 1-2 минуты.")
    
    result = agent.run_pipeline(files, update.message.text)
    
    if result["status"] == "success":
        analysis = result["analysis"]
        await update.message.reply_text(
            f"📊 Анализ завершён:\n"
            f"• Требований: {len(analysis.get('requirements', []))}"
        )
        
        if result["proposal_file"] and os.path.exists(result["proposal_file"]):
            with open(result["proposal_file"], 'rb') as f:
                await update.message.reply_document(
                    document=f,
                    filename=os.path.basename(result["proposal_file"]),
                    caption="📄 Коммерческое предложение"
                )
    else:
        await update.message.reply_text(f"❌ Ошибка: {result.get('error', 'неизвестная')}")

async def clear_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_sessions[user_id] = {"files": []}
    await update.message.reply_text("🧹 Файлы очищены.")

# ============ ЗАПУСК ============

def main():
    app = Application.builder().token(Config.TELEGRAM_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("clear", clear_command))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    
    print("🤖 Бот запущен! Найди @commercial_pro_bot в Telegram")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()