import logging
from telegram import Update
from telegram.ext import ContextTypes
from services.api_client import APIClient
from services.message_service import MessageService
from config import CHOOSING_ACTION, TYPING_EMAIL, REG_CHOOSING_ROLE

logger = logging.getLogger(__name__)


class AuthHandlers:
    @staticmethod
    async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            if 'auth_token' in context.user_data:
                token = context.user_data['auth_token']
                profile_result = await APIClient.get_user_profile(token)

                if profile_result['success']:
                    await AuthHandlers.show_user_status(update, profile_result['profile'])
                    return None

            await MessageService.send_with_retry(
                update,
                '👋 Добро пожаловать в систему мероприятий HITs!\n'
                'Для доступа к мероприятиям компаний-партнеров необходимо авторизоваться.',
                reply_markup=MessageService.get_auth_keyboard()
            )
            return CHOOSING_ACTION

        except Exception as e:
            logger.error(f"Error in start: {e}")
            await MessageService.send_with_retry(
                update,
                '⚠️ Произошла ошибка. Попробуйте еще раз.',
                reply_markup=MessageService.get_start_keyboard()
            )
            return None

    @staticmethod
    async def choose_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            action = update.message.text
            context.user_data['action'] = action

            if action == 'Войти':
                await MessageService.send_with_retry(
                    update,
                    'Введите ваш email:',
                    reply_markup=MessageService.get_cancel_keyboard()
                )
                return TYPING_EMAIL
            elif action == 'Зарегистрироваться':
                context.user_data['telegram_id'] = str(update.effective_user.id)
                await MessageService.send_with_retry(
                    update,
                    'Выберите вашу роль:',
                    reply_markup=MessageService.get_role_keyboard()
                )
                return REG_CHOOSING_ROLE

        except Exception as e:
            logger.error(f"Error in choose_action: {e}")
            return None

    @staticmethod
    async def show_user_status(update: Update, profile: dict):
        try:
            is_approved = profile.get('isApproved', False)
            role = profile.get('role', '')
            role_lower = role.lower()
            name = profile.get('name', 'Пользователь')
            email = profile.get('email', '')

            if is_approved:
                if role_lower == 'student':
                    message = (
                        f'🎓 Добро пожаловать, {name}!\n\n'
                        f'• Имя: {name}\n• Email: {email}\n• Роль: Студент\n'
                        f'• Статус: ✅ Подтвержден\n\nТеперь вы можете записываться на мероприятия!'
                    )
                    keyboard = MessageService.get_main_keyboard(role)

                elif role_lower == 'manager':
                    company_name = profile.get('companyName', 'Не указана')
                    message = (
                        f'💼 Добро пожаловать, {name}!\n\n'
                        f'• Имя: {name}\n• Email: {email}\n• Роль: Менеджер\n'
                        f'• Компания: {company_name}\n• Статус: ✅ Подтвержден\n\n'
                        f'Теперь вы можете управлять мероприятиями!'
                    )
                    keyboard = MessageService.get_main_keyboard(role)

                else:
                    # Assume admin/decanat role
                    if role_lower in ['admin', 'dean', 'decanat', 'деканат', 'deanery']:
                        message = (
                            f'🛡️ Добро пожаловать, {name}!\n\n'
                            f'• Имя: {name}\n• Email: {email}\n• Роль: Деканат/Админ\n'
                            f'• Статус: ✅ Подтвержден\n\nУправляйте компаниями и пользователями.'
                        )
                        keyboard = MessageService.get_main_keyboard(role)
                    else:
                        message = f'Добро пожаловать, {name}!'
                        keyboard = MessageService.get_start_keyboard()

            else:
                if role_lower == 'student':
                    message = (
                        f'👋 Привет, {name}!\n\n'
                        f'• Имя: {name}\n• Email: {email}\n• Роль: Студент\n'
                        f'• Статус: ⏳ Ожидает подтверждения\n\n'
                        f'Ваша заявка отправлена на модерацию деканату.'
                    )
                elif role_lower == 'manager':
                    message = (
                        f'👋 Привет, {name}!\n\n'
                        f'• Имя: {name}\n• Email: {email}\n• Роль: Менеджер\n'
                        f'• Статус: ⏳ Ожидает подтверждения\n\n'
                        f'Ваша заявка отправлена на модерацию.'
                    )
                else:
                    if role_lower in ['admin', 'dean', 'decanat', 'деканат', 'deanery']:
                        message = (
                            f'👋 Привет, {name}!\n\n'
                            f'• Имя: {name}\n• Email: {email}\n• Роль: Деканат/Админ\n'
                            f'• Статус: ⏳ Ожидает подтверждения\n\n'
                            f'Ваша заявка отправлена на модерацию.'
                        )
                    else:
                        message = f'Привет, {name}! Ваша заявка на рассмотрении.'

                keyboard = MessageService.get_unapproved_keyboard()

            await MessageService.send_with_retry(
                update,
                message,
                reply_markup=keyboard
            )

        except Exception as e:
            logger.error(f"Error showing user status: {e}")
            await MessageService.send_with_retry(
                update,
                '⚠️ Ошибка при отображении статуса.',
                reply_markup=MessageService.get_start_keyboard()
            )