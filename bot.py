from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, ConversationHandler, CallbackQueryHandler
from config import TELEGRAM_BOT_TOKEN, ADMIN_GROUP_ID
from database import Database
from bot_handlers import BotHandlers, PHONE, QUESTION

def main():
    # Database va servislarni yaratish
    db = Database('geeks_bot.db')
    # Ensure DB has admin_message_id column for linking admin group messages
    try:
        db.ensure_admin_column()
    except Exception:
        pass
    
    # Bot yaratish
    updater = Updater(token=TELEGRAM_BOT_TOKEN, use_context=True)
    dispatcher = updater.dispatcher
    # Diagnostics: print webhook info to help debug 'Conflict' errors
    try:
        info = updater.bot.get_webhook_info()
        print('Webhook info:', info.to_dict() if hasattr(info, 'to_dict') else info)
    except Exception as e:
        print('get_webhook_info error:', e)

    # Ensure any previous webhook is removed to avoid getUpdates conflict
    try:
        updater.bot.delete_webhook(drop_pending_updates=True)
        print('Called delete_webhook(drop_pending_updates=True)')
    except Exception as e:
        print('delete_webhook error:', e)
    
    # Handlers yaratish
    bot_handlers = BotHandlers(updater.bot, db)
    # CallbackQuery handler for inline buttons in admin group
    dispatcher.add_handler(CallbackQueryHandler(bot_handlers.handle_reply_button, pattern=r'^reply_q:'))
    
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
    # Admin reply handlers: accept replies in admin group and in private admin chats
    if ADMIN_GROUP_ID:
        dispatcher.add_handler(MessageHandler(Filters.chat(int(ADMIN_GROUP_ID)) & ~Filters.command, bot_handlers.admin_reply))
    # Handle private replies from admins (ADMIN_IDS) as well
    dispatcher.add_handler(MessageHandler(Filters.chat_type.private & ~Filters.command, bot_handlers.admin_reply))

    # Default handler (noma'lum xabarlar uchun) — only in private chats
    dispatcher.add_handler(MessageHandler(Filters.chat_type.private & Filters.text & ~Filters.command, bot_handlers.start))
    
    # Botni ishga tushirish
    print("Bot ishga tushmoqda...")
    try:
        updater.start_polling()
    except Exception as e:
        print(f"Botni ishga tushirishda xato: {e}")
        raise
    updater.idle()

if __name__ == '__main__':
    main()

