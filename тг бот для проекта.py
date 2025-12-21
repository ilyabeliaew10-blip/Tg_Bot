
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Словарь для хранения ссылок пользователей
user_links = {}

# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отправляет приветственное сообщение"""
    user = update.effective_user
    welcome_text = f"""
👋 Привет, {user.first_name}!

Я - музыкальный бот для обмена ссылками на музыку!

🎵 Доступные команды:
/start - Начать работу
/add - Добавить ссылку на музыку
/my_links - Мои добавленные ссылки
/all_links - Все ссылки от всех пользователей
/help - Помощь

Просто отправьте мне ссылку, и я её сохраню!
"""
    await update.message.reply_text(welcome_text)

# Команда /help
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает помощь"""
    help_text = """
📚 Как пользоваться ботом:

1. Чтобы добавить ссылку:
   - Нажмите /add или просто отправьте ссылку
   - Формат: [Название] - [Исполнитель] - [ссылка]

2. Примеры ссылок:
   • YouTube: https://youtube.com/watch?v=...
   • Spotify: https://open.spotify.com/track/...
   • Яндекс.Музыка: https://music.yandex.ru/album/...
   • SoundCloud: https://soundcloud.com/...

3. Команды:
   /add - добавить ссылку
   /my_links - мои ссылки
   /all_links - все ссылки
   /help - эта справка
"""
    await update.message.reply_text(help_text)

# Обработка обычных сообщений (ссылок)
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает текстовые сообщения"""
    user_id = update.effective_user.id
    text = update.message.text

    # Проверяем, похоже ли сообщение на ссылку
    if text.startswith('http://') or text.startswith('https://'):
        # Сохраняем ссылку
        if user_id not in user_links:
            user_links[user_id] = []

        user_links[user_id].append({
            'link': text,
            'description': 'Без описания'
        })

        await update.message.reply_text("✅ Ссылка сохранена! Добавьте описание: /add [описание]")
    else:
        await update.message.reply_text("Отправьте ссылку или используйте команды:\n/add - добавить ссылку\n/my_links - мои ссылки")

# Команда /add
async def add_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Добавляет ссылку с описанием"""
    args = context.args

    if not args:
        await update.message.reply_text(
            "Чтобы добавить ссылку с описанием, используйте:\n"
            "/add Название - Исполнитель - ссылка\n\n"
            "Пример:\n"
            "/add Bohemian Rhapsody - Queen - https://youtube.com/watch?v=..."
        )
        return

    # Объединяем все аргументы в одну строку
    full_text = ' '.join(args)

    # Простой парсинг (можно улучшить)
    parts = full_text.split(' - ')

    if len(parts) < 3:
        await update.message.reply_text("Используйте формат: Название - Исполнитель - ссылка")
        return

    title = parts[0].strip()
    artist = parts[1].strip()
    link = parts[2].strip()

    user_id = update.effective_user.id

    # Сохраняем в словарь
    if user_id not in user_links:
        user_links[user_id] = []

    user_links[user_id].append({
        'link': link,
        'title': title,
        'artist': artist,
        'description': f"{title} - {artist}"
    })

    await update.message.reply_text(f"✅ Добавлено!\n🎵 {title}\n🎤 {artist}")

# Команда /my_links
async def my_links(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает ссылки текущего пользователя"""
    user_id = update.effective_user.id

    if user_id not in user_links or not user_links[user_id]:
        await update.message.reply_text("У вас пока нет сохранённых ссылок. Добавьте первую: /add")
        return

    message = "🎵 Ваши музыкальные ссылки:\n\n"

    for i, link_data in enumerate(user_links[user_id], 1):
        title = link_data.get('title', 'Без названия')
        artist = link_data.get('artist', 'Неизвестный исполнитель')
        link = link_data['link']

        message += f"{i}. **{title}** - {artist}\n{link}\n\n"

    await update.message.reply_text(message, parse_mode='Markdown')

# Команда /all_links
async def all_links(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает все ссылки от всех пользователей"""
    if not user_links:
        await update.message.reply_text("Пока никто не добавил ссылок. Будьте первым!")
        return

    message = "🎵 Все музыкальные ссылки:\n\n"
    total_count = 0

    for user_id, links in user_links.items():
        # Получаем имя пользователя
        user = update.effective_user
        username = user.username or f"Пользователь {user_id}"

        message += f"👤 От {username}:\n"

        for link_data in links:
            total_count += 1
            title = link_data.get('title', 'Без названия')
            artist = link_data.get('artist', 'Неизвестный исполнитель')
            link = link_data['link']

            message += f"   • {title} - {artist}\n     {link}\n"

        message += "\n"

    message += f"\nВсего ссылок: {total_count}"

    await update.message.reply_text(message)

# Обработка ошибок
async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает ошибки"""
    logger.warning(f"Update {update} caused error {context.error}")
    await update.message.reply_text("Произошла ошибка. Попробуйте еще раз.")

# Основная функция
def main():
    """Запуск бота"""
    # Вставьте сюда ваш токен от BotFather
    TOKEN = "8442688183:AAFMaKbbsNOGuhkLKZxlmPsmeGxQYt8-SO0"

    # Создаем приложение
    application = Application.builder().token(TOKEN).build()

    # Регистрируем обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("add", add_link))
    application.add_handler(CommandHandler("my_links", my_links))
    application.add_handler(CommandHandler("all_links", all_links))

    # Регистрируем обработчик текстовых сообщений
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Регистрируем обработчик ошибок
    application.add_error_handler(error_handler)

    # Запускаем бота
    print("🎵 Бот запущен! Нажмите Ctrl+C для остановки.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
