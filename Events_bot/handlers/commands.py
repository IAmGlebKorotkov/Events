import logging
from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from telegram.error import BadRequest
from services.api_client import APIClient
from services.message_service import MessageService
from config import CONFIRM_LOGOUT
from handlers.conversation import ConversationHandlers

logger = logging.getLogger(__name__)


class CommandHandlers:
    @staticmethod
    async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
        await MessageService.send_with_retry(
            update,
            'Действие отменено.',
            reply_markup=MessageService.get_start_keyboard()
        )
        context.user_data.clear()
        return ConversationHandler.END

    @staticmethod
    async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        help_text = """
        📚 Система мероприятий HITs

        Основные команды:
        /start - начать работу/проверить статус
        /profile - посмотреть свой профиль
        /help - показать справку
        /cancel - отменить текущее действие
        """
        await MessageService.send_with_retry(update, help_text)

    @staticmethod
    async def profile_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if 'auth_token' not in context.user_data:
            await MessageService.send_with_retry(
                update,
                '❌ Вы не авторизованы. Используйте /start для входа.',
                reply_markup=MessageService.get_start_keyboard()
            )
            return

        token = context.user_data['auth_token']
        profile_result = await APIClient.get_user_profile(token)

        if profile_result['success']:
            from handlers.auth import AuthHandlers
            await AuthHandlers.show_user_status(update, profile_result['profile'])
        else:
            await MessageService.send_with_retry(
                update,
                '❌ Не удалось получить профиль. Возможно, сессия истекла.',
                reply_markup=MessageService.get_start_keyboard()
            )

    @staticmethod
    async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            text = update.message.text
            logger.info(f"handle_message called with text: '{text}'")
            logger.info(f"User data keys: {list(context.user_data.keys())}")

            if text == 'Выход' or text == '🚪 Выход':
                logger.info(f"Logout button pressed: '{text}'")
                await CommandHandlers.handle_logout_direct(update, context)
                return None

            if text == 'Мой профиль' or text == '👤 Мой профиль':
                logger.info(f"Profile button pressed: '{text}'")
                await CommandHandlers.profile_command(update, context)
                return None

            if text == 'Доступные мероприятия' or text == 'Все мероприятия':
                logger.info(f"Available events button pressed: '{text}'")
                await CommandHandlers.show_available_events(update, context)
                return None

            if text == 'Мои записи':
                logger.info(f"Registered events button pressed: '{text}'")
                await CommandHandlers.show_registered_events(update, context)
                return None

            if text == 'Помощь':
                logger.info(f"Help button pressed: '{text}'")
                await CommandHandlers.show_help(update, context)
                return None

            if context.user_data.get('waiting_logout_confirmation'):
                if text in ['Да, выйти', 'Нет, остаться', '✅ Да, выйти', '❌ Нет, остаться']:
                    logger.info(f"Logout confirmation: '{text}'")
                    await CommandHandlers.handle_logout_confirmation(update, context, text)
                    return None

            return None

        except Exception as e:
            logger.error(f"Error in message handler: {e}")
            return None

    @staticmethod
    async def handle_logout_direct(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            logger.info("handle_logout_direct called")
            
            if 'auth_token' not in context.user_data:
                logger.info("No auth token found")
                await MessageService.send_with_retry(
                    update,
                    'Вы не авторизованы.',
                    reply_markup=MessageService.get_start_keyboard()
                )
                return

            logger.info("Sending logout confirmation message")
            await MessageService.send_with_retry(
                update,
                'Вы уверены, что хотите выйти из системы?',
                reply_markup=MessageService.get_logout_confirmation_keyboard()
            )
            
            context.user_data['waiting_logout_confirmation'] = True
            logger.info("Set waiting_logout_confirmation flag")

        except Exception as e:
            logger.error(f"Error in direct logout handler: {e}")
            await MessageService.send_with_retry(
                update,
                'Ошибка при обработке выхода.',
                reply_markup=MessageService.get_start_keyboard()
            )

    @staticmethod
    async def handle_logout_confirmation(update: Update, context: ContextTypes.DEFAULT_TYPE, user_choice: str):
        try:
            context.user_data.pop('waiting_logout_confirmation', None)

            if user_choice in ['Да, выйти', '✅ Да, выйти']:
                if 'auth_token' in context.user_data:
                    token = context.user_data['auth_token']
                    logout_result = await APIClient.logout_user(token)

                    if logout_result['success']:
                        message = '👋 Вы успешно вышли из системы! До свидания!'
                    else:
                        error_details = logout_result.get('details', '')
                        message = f'⚠️ Ошибка при выходе: {logout_result.get("error", "Неизвестная ошибка")}'
                        if error_details:
                            message += f'\nДетали: {error_details}'
                else:
                    message = '👋 До свидания!'

                context.user_data.clear()

                await MessageService.send_with_retry(
                    update,
                    message,
                    reply_markup=MessageService.get_start_keyboard()
                )

            elif user_choice in ['Нет, остаться', '❌ Нет, остаться']:
                if 'auth_token' in context.user_data:
                    token = context.user_data['auth_token']
                    profile_result = await APIClient.get_user_profile(token)

                    if profile_result['success']:
                        from handlers.auth import AuthHandlers
                        await AuthHandlers.show_user_status(update, profile_result['profile'])
                    else:
                        await MessageService.send_with_retry(
                            update,
                            'Возвращаемся в главное меню...',
                            reply_markup=MessageService.get_start_keyboard()
                        )
                else:
                    await MessageService.send_with_retry(
                        update,
                        'Возвращаемся в главное меню...',
                        reply_markup=MessageService.get_start_keyboard()
                    )

        except Exception as e:
            logger.error(f"Error in logout confirmation: {e}")
            await MessageService.send_with_retry(
                update,
                '⚠️ Ошибка при обработке выхода.',
                reply_markup=MessageService.get_start_keyboard()
            )

    @staticmethod
    async def test_keyboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            keyboard = MessageService.get_main_keyboard('student')
            await MessageService.send_with_retry(
                update,
                'Тестовая клавиатура:',
                reply_markup=keyboard
            )
        except Exception as e:
            logger.error(f"Error in test keyboard: {e}")

    @staticmethod
    async def show_available_events(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            if 'auth_token' not in context.user_data:
                await MessageService.send_with_retry(
                    update,
                    '❌ Вы не авторизованы. Используйте /start для входа.',
                    reply_markup=MessageService.get_start_keyboard()
                )
                return

            token = context.user_data['auth_token']
            
            await MessageService.send_with_retry(update, "🔄 Загружаем доступные мероприятия...")
            
            events_result = await APIClient.get_available_events(token)
            
            if events_result['success']:
                events = events_result['events']
                formatted_message, keyboard = MessageService.format_events_list(events)
                
                await MessageService.send_with_retry(
                    update,
                    formatted_message,
                    parse_mode='Markdown',
                    reply_markup=keyboard
                )
            else:
                error_msg = events_result.get('error', 'Неизвестная ошибка')
                details = events_result.get('details', '')
                error_text = f'❌ {error_msg}'
                if details:
                    error_text += f'\nДетали: {details}'
                
                await MessageService.send_with_retry(
                    update,
                    error_text,
                    reply_markup=MessageService.get_main_keyboard('student')
                )
                
        except Exception as e:
            logger.error(f"Error in show_available_events: {e}")
            await MessageService.send_with_retry(
                update,
                '⚠️ Ошибка при получении мероприятий. Попробуйте еще раз.',
                reply_markup=MessageService.get_main_keyboard('student')
            )

    @staticmethod
    async def show_registered_events(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            if 'auth_token' not in context.user_data:
                await MessageService.send_with_retry(
                    update,
                    '❌ Вы не авторизованы. Используйте /start для входа.',
                    reply_markup=MessageService.get_start_keyboard()
                )
                return

            token = context.user_data['auth_token']
            
            await MessageService.send_with_retry(update, "🔄 Загружаем ваши записи...")
            
            events_result = await APIClient.get_registered_events(token)
            
            if events_result['success']:
                events = events_result['events']
                formatted_message, keyboard = MessageService.format_registered_events_list(events)
                
                await MessageService.send_with_retry(
                    update,
                    formatted_message,
                    parse_mode='Markdown',
                    reply_markup=keyboard
                )
            else:
                error_msg = events_result.get('error', 'Неизвестная ошибка')
                details = events_result.get('details', '')
                error_text = f'❌ {error_msg}'
                if details:
                    error_text += f'\nДетали: {details}'
                
                await MessageService.send_with_retry(
                    update,
                    error_text,
                    reply_markup=MessageService.get_main_keyboard('student')
                )
                
        except Exception as e:
            logger.error(f"Error in show_registered_events: {e}")
            await MessageService.send_with_retry(
                update,
                '⚠️ Ошибка при получении записей. Попробуйте еще раз.',
                reply_markup=MessageService.get_main_keyboard('student')
            )

    @staticmethod
    async def show_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            help_text = (
                "🆘 **Помощь**\n\n"
                "Если у вас возникли вопросы или проблемы с использованием бота, "
                "обратитесь за помощью к администратору:\n\n"
                "📧 **Контакт для помощи:** @GlebKorotkov0\n\n"
                "Опишите вашу проблему, и мы обязательно поможем!"
            )
            
            await MessageService.send_with_retry(
                update,
                help_text,
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"Error in show_help: {e}")
            await MessageService.send_with_retry(
                update,
                '⚠️ Ошибка при отображении справки.',
                reply_markup=MessageService.get_main_keyboard('student')
            )

    @staticmethod
    async def handle_callback_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            query = update.callback_query
            await query.answer()
            
            callback_data = query.data
            logger.info(f"Callback query received: {callback_data}")
            
            if 'auth_token' not in context.user_data:
                await query.edit_message_text(
                    '❌ Вы не авторизованы. Используйте /start для входа.',
                    reply_markup=None
                )
                return
            
            if callback_data.startswith('register_'):
                event_id = callback_data.replace('register_', '')
                await CommandHandlers.register_for_event_callback(query, context, event_id)
            
            elif callback_data.startswith('cancel_'):
                event_id = callback_data.replace('cancel_', '')
                await CommandHandlers.cancel_registration_callback(query, context, event_id)
            
        except BadRequest as e:
            logger.error(f"BadRequest in callback handler: {e}")
        except Exception as e:
            logger.error(f"Error in callback handler: {e}")
            try:
                await query.edit_message_text(
                    '⚠️ Произошла ошибка при обработке запроса.',
                    reply_markup=None
                )
            except:
                pass

    @staticmethod
    async def register_for_event_callback(query, context: ContextTypes.DEFAULT_TYPE, event_id: str):
        try:
            token = context.user_data['auth_token']
            
            await query.edit_message_text(
                '🔄 Регистрируем вас на мероприятие...',
                reply_markup=None
            )
            
            registration_result = await APIClient.register_for_event(token, event_id)
            
            if registration_result['success']:
                await query.edit_message_text(
                    '✅ Вы успешно зарегистрированы на мероприятие!\n\n'
                    'Можете вернуться к списку мероприятий или проверить свои записи.',
                    reply_markup=None
                )
            else:
                error_msg = registration_result.get('error', 'Неизвестная ошибка')
                details = registration_result.get('details', '')
                error_text = f'❌ Ошибка регистрации: {error_msg}'
                if details:
                    error_text += f'\nДетали: {details}'
                
                await query.edit_message_text(
                    error_text,
                    reply_markup=None
                )
                
        except Exception as e:
            logger.error(f"Error in register_for_event_callback: {e}")
            await query.edit_message_text(
                '⚠️ Ошибка при регистрации на мероприятие.',
                reply_markup=None
            )

    @staticmethod
    async def cancel_registration_callback(query, context: ContextTypes.DEFAULT_TYPE, event_id: str):
        try:
            token = context.user_data['auth_token']
            
            await query.edit_message_text(
                '🔄 Отменяем вашу регистрацию на мероприятие...',
                reply_markup=None
            )
            
            cancel_result = await APIClient.cancel_event_registration(token, event_id)
            
            if cancel_result['success']:
                await query.edit_message_text(
                    '✅ Ваша регистрация на мероприятие успешно отменена!\n\n'
                    'Можете вернуться к списку мероприятий или проверить свои записи.',
                    reply_markup=None
                )
            else:
                error_msg = cancel_result.get('error', 'Неизвестная ошибка')
                details = cancel_result.get('details', '')
                error_text = f'❌ Ошибка отмены регистрации: {error_msg}'
                if details:
                    error_text += f'\nДетали: {details}'
                
                await query.edit_message_text(
                    error_text,
                    reply_markup=None
                )
                
        except Exception as e:
            logger.error(f"Error in cancel_registration_callback: {e}")
            await query.edit_message_text(
                '⚠️ Ошибка при отмене регистрации на мероприятие.',
                reply_markup=None
            )