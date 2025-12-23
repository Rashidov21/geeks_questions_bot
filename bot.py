from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, ConversationHandler
from config import TELEGRAM_BOT_TOKEN
from database import Database
from chatgpt_service import ChatGPTService
from bot_handlers import BotHandlers, PHONE, QUESTION

def main():
    # Database va servislarni yaratish
    db = Database('geeks_bot.db')
    chatgpt = ChatGPTService(db=db)
    
    # Bot yaratish
    updater = Updater(token=TELEGRAM_BOT_TOKEN, use_context=True)
    dispatcher = updater.dispatcher
    
    # Handlers yaratish
    bot_handlers = BotHandlers(updater.bot, db, chatgpt)
    
    # Conversation handler (savol berish uchun)
    question_handler = ConversationHandler(
        entry_points=[MessageHandler(Filters.regex('^📝 Savol berish$'), bot_handlers.ask_question)],
        states={
            PHONE: [
                MessageHandler(Filters.contact, bot_handlers.get_phone),
                MessageHandler(Filters.text & ~Filters.command, bot_handlers.get_phone)
            ],
            QUESTION: [MessageHandler(Filters.text & ~Filters.command, bot_handlers.get_question)]
        },
        fallbacks=[CommandHandler('cancel', bot_handlers.cancel)]
    )
    
    # Handlers ni qo'shish
    dispatcher.add_handler(CommandHandler('start', bot_handlers.start))
    dispatcher.add_handler(question_handler)
    dispatcher.add_handler(MessageHandler(Filters.regex('^⭐ Eng ko\'p savollar$'), bot_handlers.show_faq))
    dispatcher.add_handler(MessageHandler(Filters.regex('^🎓 Kurslarimiz$'), bot_handlers.show_courses))
    dispatcher.add_handler(MessageHandler(Filters.regex('^🎓 Sinov darsiga yozilish$'), bot_handlers.course_interest))
    dispatcher.add_handler(MessageHandler(Filters.regex('^❓ Yana savol berish$'), bot_handlers.ask_question))
    
    # Default handler (noma'lum xabarlar uchun)
    dispatcher.add_handler(MessageHandler(Filters.text & ~Filters.command, bot_handlers.start))
    
    # Botni ishga tushirish
    print("Bot ishga tushmoqda...")
    updater.start_polling()
    updater.idle()

if __name__ == '__main__':
    main()

