import logging
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ConversationHandler
from config import BOT_TOKEN, TELEGRAM_TIMEOUT
from config import CHOOSING_ACTION, TYPING_EMAIL, TYPING_PASSWORD, CONFIRM_LOGOUT
from config import REG_CHOOSING_ROLE, REG_TYPING_COMPANY, REG_TYPING_NAME, REG_TYPING_EMAIL, REG_TYPING_PASSWORD
from handlers.auth import AuthHandlers
from handlers.conversation import ConversationHandlers
from handlers.commands import CommandHandlers

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO,
    handlers=[
        logging.FileHandler('bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


async def error_handler(update: object, context):
    logger.error("Exception while handling an update:", exc_info=context.error)


def main():
    try:
        application = Application.builder() \
            .token(BOT_TOKEN) \
            .read_timeout(TELEGRAM_TIMEOUT) \
            .write_timeout(TELEGRAM_TIMEOUT) \
            .connect_timeout(TELEGRAM_TIMEOUT) \
            .pool_timeout(TELEGRAM_TIMEOUT) \
            .build()

        conv_handler = ConversationHandler(
            entry_points=[CommandHandler('start', AuthHandlers.start)],
            states={
                CHOOSING_ACTION: [
                    MessageHandler(filters.Regex('^(Войти|Зарегистрироваться)$'), AuthHandlers.choose_action)
                ],
                TYPING_EMAIL: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, ConversationHandlers.input_login_email)
                ],
                TYPING_PASSWORD: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, ConversationHandlers.input_login_password)
                ],
                REG_CHOOSING_ROLE: [
                    MessageHandler(filters.Regex('^(Student|Manager)$'), ConversationHandlers.choose_register_role)
                ],
                REG_TYPING_COMPANY: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, ConversationHandlers.input_register_company)
                ],
                REG_TYPING_NAME: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, ConversationHandlers.input_register_name)
                ],
                REG_TYPING_EMAIL: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, ConversationHandlers.input_register_email)
                ],
                REG_TYPING_PASSWORD: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, ConversationHandlers.input_register_password)
                ],
                CONFIRM_LOGOUT: [
                    MessageHandler(filters.Regex('^(✅ Да, выйти|❌ Нет, остаться)$'),
                                   ConversationHandlers.confirm_logout)
                ],
            },
            fallbacks=[
                CommandHandler('cancel', CommandHandlers.cancel),
                CommandHandler('help', CommandHandlers.help_command),
                CommandHandler('start', AuthHandlers.start),
                MessageHandler(filters.TEXT & ~filters.COMMAND, CommandHandlers.handle_message)
            ]
        )

        application.add_handler(conv_handler)
        application.add_handler(CommandHandler("profile", CommandHandlers.profile_command))
        application.add_handler(CommandHandler("help", CommandHandlers.help_command))
        application.add_handler(CommandHandler("cancel", CommandHandlers.cancel))
        application.add_handler(CommandHandler("test", CommandHandlers.test_keyboard))
        
        application.add_handler(CallbackQueryHandler(CommandHandlers.handle_callback_query))
        
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, CommandHandlers.handle_message))

        application.add_error_handler(error_handler)

        logger.info("Бот запускается...")
        application.run_polling(
            poll_interval=2.0,
            timeout=TELEGRAM_TIMEOUT,
            drop_pending_updates=True
        )

    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        raise


if __name__ == '__main__':
    main()