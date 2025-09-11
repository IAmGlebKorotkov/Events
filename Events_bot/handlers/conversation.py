import logging
from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from services.api_client import APIClient
from services.message_service import MessageService
from config import TYPING_PASSWORD, CONFIRM_LOGOUT
from config import REG_TYPING_COMPANY, REG_TYPING_NAME, REG_TYPING_EMAIL, REG_TYPING_PASSWORD

logger = logging.getLogger(__name__)


class ConversationHandlers:
    @staticmethod
    async def input_login_email(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            context.user_data['login_email'] = update.message.text
            await MessageService.send_with_retry(
                update,
                'Введите ваш пароль:',
                reply_markup=MessageService.get_cancel_keyboard()
            )
            return TYPING_PASSWORD
        except Exception as e:
            logger.error(f"Error in input_login_email: {e}")
            return None

    @staticmethod
    async def input_login_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            email = context.user_data['login_email']
            password = update.message.text

            await MessageService.send_with_retry(update, "🔐 Проверяем данные...")

            login_result = await APIClient.login_user(email, password)

            if login_result['success']:
                response_data = login_result['data']

                token = (
                        response_data.get('token') or
                        response_data.get('accessToken') or
                        response_data.get('access_token') or
                        response_data.get('jwtToken') or
                        response_data.get('accessToken') or
                        response_data
                )

                if token and isinstance(token, str):
                    context.user_data['auth_token'] = token
                    logger.info(f"Token saved: {token[:20]}...")

                    profile_result = await APIClient.get_user_profile(token)

                    if profile_result['success']:
                        from handlers.auth import AuthHandlers
                        await AuthHandlers.show_user_status(update, profile_result['profile'])
                    else:
                        await MessageService.send_with_retry(
                            update,
                            '❌ Ошибка получения профиля.',
                            reply_markup=MessageService.get_start_keyboard()
                        )
                    context.user_data.pop('login_email', None)
                    return ConversationHandler.END
                else:
                    await MessageService.send_with_retry(
                        update,
                        '❌ Токен не получен от сервера.',
                        reply_markup=MessageService.get_start_keyboard()
                    )
                    context.user_data.pop('login_email', None)
                    return ConversationHandler.END
            else:
                error_msg = login_result.get('error', 'Неизвестная ошибка')
                details = login_result.get('details', '')
                error_text = f'❌ {error_msg}'
                if details:
                    error_text += f'\nДетали: {details}'

                await MessageService.send_with_retry(
                    update,
                    error_text,
                    reply_markup=MessageService.get_start_keyboard()
                )
                context.user_data.pop('login_email', None)
                return ConversationHandler.END

        except Exception as e:
            logger.error(f"Error in login handler: {e}")
            await MessageService.send_with_retry(
                update,
                '⚠️ Ошибка при входе. Попробуйте еще раз.',
                reply_markup=MessageService.get_start_keyboard()
            )
            return None

    @staticmethod
    async def choose_register_role(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            role = update.message.text
            context.user_data['role'] = role
            # If Manager, ask for company name first
            if role.lower() == 'manager':
                await MessageService.send_with_retry(
                    update,
                    'Укажите название вашей компании:',
                    reply_markup=MessageService.get_cancel_keyboard()
                )
                return REG_TYPING_COMPANY
            else:
                await MessageService.send_with_retry(
                    update,
                    'Введите ваше ФИО:',
                    reply_markup=MessageService.get_cancel_keyboard()
                )
                return REG_TYPING_NAME
        except Exception as e:
            logger.error(f"Error in choose_register_role: {e}")
            return None

    @staticmethod
    async def input_register_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            context.user_data['name'] = update.message.text
            await MessageService.send_with_retry(
                update,
                'Введите ваш email:',
                reply_markup=MessageService.get_cancel_keyboard()
            )
            return REG_TYPING_EMAIL
        except Exception as e:
            logger.error(f"Error in input_register_name: {e}")
            return None

    @staticmethod
    async def input_register_company(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            context.user_data['companyName'] = update.message.text
            await MessageService.send_with_retry(
                update,
                'Введите ваше ФИО:',
                reply_markup=MessageService.get_cancel_keyboard()
            )
            return REG_TYPING_NAME
        except Exception as e:
            logger.error(f"Error in input_register_company: {e}")
            return None

    @staticmethod
    async def input_register_email(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            context.user_data['email'] = update.message.text
            await MessageService.send_with_retry(
                update,
                'Придумайте пароль:',
                reply_markup=MessageService.get_cancel_keyboard()
            )
            return REG_TYPING_PASSWORD
        except Exception as e:
            logger.error(f"Error in input_register_email: {e}")
            return None

    @staticmethod
    async def input_register_password(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            context.user_data['password'] = update.message.text

            register_result = await APIClient.register_user(context.user_data)

            if register_result['success'] and (token := register_result.get('token')):
                # Сохраняем токен в user_data
                context.user_data['auth_token'] = token
                logger.info(f"Token saved after registration: {token[:20]}...")

                profile_result = await APIClient.get_user_profile(token)

                if profile_result['success']:
                    from handlers.auth import AuthHandlers
                    await AuthHandlers.show_user_status(update, profile_result['profile'])
                else:
                    await MessageService.send_with_retry(
                        update,
                        '🎉 Регистрация завершена! Используйте /start для проверки статуса.',
                        reply_markup=MessageService.get_start_keyboard()
                    )
            else:
                error_msg = register_result.get('error', 'Неизвестная ошибка')
                details = register_result.get('details', '')
                error_text = f'❌ {error_msg}'
                if details:
                    error_text += f'\nДетали: {details}'

                await MessageService.send_with_retry(
                    update,
                    error_text,
                    reply_markup=MessageService.get_start_keyboard()
                )

            keys_to_keep = ['auth_token']
            for key in list(context.user_data.keys()):
                if key not in keys_to_keep:
                    del context.user_data[key]

            return ConversationHandler.END

        except Exception as e:
            logger.error(f"Error in registration: {e}")
            await MessageService.send_with_retry(
                update,
                '⚠️ Ошибка при регистрации. Попробуйте еще раз.',
                reply_markup=MessageService.get_start_keyboard()
            )
            return None

    @staticmethod
    async def handle_logout(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            if 'auth_token' not in context.user_data:
                await MessageService.send_with_retry(
                    update,
                    '❌ Вы не авторизованы.',
                    reply_markup=MessageService.get_start_keyboard()
                )
                return None

            await MessageService.send_with_retry(
                update,
                '🚪 Вы уверены, что хотите выйти из системы?',
                reply_markup=MessageService.get_logout_confirmation_keyboard()
            )
            return CONFIRM_LOGOUT

        except Exception as e:
            logger.error(f"Error in logout handler: {e}")
            return None

    @staticmethod
    async def confirm_logout(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            user_choice = update.message.text

            if user_choice == '✅ Да, выйти':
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

            elif user_choice == '❌ Нет, остаться':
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

            return None

        except Exception as e:
            logger.error(f"Error in logout confirmation: {e}")
            await MessageService.send_with_retry(
                update,
                '⚠️ Ошибка при обработке выхода.',
                reply_markup=MessageService.get_start_keyboard()
            )
            return None