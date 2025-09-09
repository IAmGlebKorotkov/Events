import asyncio
import logging
from datetime import datetime
from telegram import ReplyKeyboardMarkup, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.error import TimedOut, NetworkError
from config import MAX_RETRIES, RETRY_DELAY

logger = logging.getLogger(__name__)


class MessageService:
    @staticmethod
    async def send_with_retry(update, text: str, **kwargs):
        for attempt in range(MAX_RETRIES):
            try:
                await update.message.reply_text(text, **kwargs)
                return True
            except (TimedOut, NetworkError) as e:
                logger.warning(f"Attempt {attempt + 1} failed: {e}")
                if attempt < MAX_RETRIES - 1:
                    await asyncio.sleep(RETRY_DELAY)
                else:
                    logger.error(f"Failed to send message after {MAX_RETRIES} attempts")
                    return False
        return False

    @staticmethod
    def get_auth_keyboard():
        return ReplyKeyboardMarkup(
            [['Войти', 'Зарегистрироваться']],
            one_time_keyboard=True,
            resize_keyboard=True,
            input_field_placeholder='Выберите действие'
        )

    @staticmethod
    def get_role_keyboard():
        return ReplyKeyboardMarkup(
            [['Student', 'Manager']],
            one_time_keyboard=True,
            resize_keyboard=True
        )

    @staticmethod
    def get_cancel_keyboard():
        return ReplyKeyboardMarkup([['/cancel']], resize_keyboard=True)

    @staticmethod
    def get_start_keyboard():
        return ReplyKeyboardMarkup([['/start']], resize_keyboard=True)

    @staticmethod
    def get_main_keyboard(role: str):
        role_lower = role.lower()

        if role_lower == 'student':
            return ReplyKeyboardMarkup([
                ['Доступные мероприятия', 'Мои записи'],
                ['Мой профиль', 'Выход'],
                ['Помощь']
            ], resize_keyboard=True)
        elif role_lower == 'manager':
            return ReplyKeyboardMarkup([
                ['Создать мероприятие', 'Мои мероприятия'],
                ['Список записей', 'Мой профиль'],
                ['Выход', 'Помощь']
            ], resize_keyboard=True)
        else:
            return ReplyKeyboardMarkup([['/start']], resize_keyboard=True)

    @staticmethod
    def get_logout_confirmation_keyboard():
        return ReplyKeyboardMarkup([
            ['Да, выйти', 'Нет, остаться']
        ], one_time_keyboard=True, resize_keyboard=True)

    @staticmethod
    def format_events_list(events: list) -> tuple[str, InlineKeyboardMarkup]:
        if not events:
            return "📅 На данный момент доступных мероприятий нет.", None

        message = "📅 **Доступные мероприятия:**\n\n"
        keyboard_buttons = []
        
        for i, event in enumerate(events, 1):
            event_date = event.get('dateTime', '')
            registration_deadline = event.get('registrationDeadline', '')
            
            try:
                if event_date:
                    if event_date.endswith('Z'):
                        event_date = event_date[:-1] + '+00:00'
                    elif '.' in event_date and '+' not in event_date and 'Z' not in event_date:
                        event_date = event_date + '+00:00'
                    event_dt = datetime.fromisoformat(event_date)
                    formatted_event_date = event_dt.strftime('%d.%m.%Y %H:%M')
                else:
                    formatted_event_date = 'Не указано'
            except Exception as e:
                logger.warning(f"Error parsing event date '{event_date}': {e}")
                formatted_event_date = event_date or 'Не указано'
                
            try:
                if registration_deadline:
                    if registration_deadline.endswith('Z'):
                        registration_deadline = registration_deadline[:-1] + '+00:00'
                    elif '.' in registration_deadline and '+' not in registration_deadline and 'Z' not in registration_deadline:
                        registration_deadline = registration_deadline + '+00:00'
                    deadline_dt = datetime.fromisoformat(registration_deadline)
                    formatted_deadline = deadline_dt.strftime('%d.%m.%Y %H:%M')
                else:
                    formatted_deadline = 'Не указано'
            except Exception as e:
                logger.warning(f"Error parsing deadline date '{registration_deadline}': {e}")
                formatted_deadline = registration_deadline or 'Не указано'

            event_name = event.get('name', 'Без названия')
            event_id = event.get('id', '')
            
            message += f"**{i}. {event_name}**\n"
            message += f"📝 Описание: {event.get('description', 'Не указано')}\n"
            message += f"📅 Дата проведения: {formatted_event_date}\n"
            message += f"📍 Локация: {event.get('location', 'Не указано')}\n"
            message += f"⏰ Дедлайн регистрации: {formatted_deadline}\n"
            message += f"🏢 Компания: {event.get('companyName', 'Не указано')}\n"
            message += f"👥 Участников: {event.get('registrationsCount', 0)}\n\n"

            if event_id:
                button_text = f"📝 Записаться на: {event_name[:30]}{'...' if len(event_name) > 30 else ''}"
                keyboard_buttons.append([InlineKeyboardButton(button_text, callback_data=f"register_{event_id}")])

        keyboard = InlineKeyboardMarkup(keyboard_buttons) if keyboard_buttons else None
        return message, keyboard

    @staticmethod
    def format_registered_events_list(events: list) -> tuple[str, InlineKeyboardMarkup]:
        if not events:
            return "📋 У вас пока нет записей на мероприятия.", None

        message = "📋 **Ваши записи на мероприятия:**\n\n"
        keyboard_buttons = []
        
        for i, event in enumerate(events, 1):
            event_date = event.get('dateTime', '')
            
            try:
                if event_date:
                    if event_date.endswith('Z'):
                        event_date = event_date[:-1] + '+00:00'
                    elif '.' in event_date and '+' not in event_date and 'Z' not in event_date:
                        event_date = event_date + '+00:00'
                    event_dt = datetime.fromisoformat(event_date)
                    formatted_event_date = event_dt.strftime('%d.%m.%Y %H:%M')
                else:
                    formatted_event_date = 'Не указано'
            except Exception as e:
                logger.warning(f"Error parsing registered event date '{event_date}': {e}")
                formatted_event_date = event_date or 'Не указано'

            event_name = event.get('name', 'Без названия')
            event_id = event.get('id', '')
            
            message += f"**{i}. {event_name}**\n"
            message += f"📝 Описание: {event.get('description', 'Не указано')}\n"
            message += f"📅 Дата проведения: {formatted_event_date}\n"
            message += f"🏢 Компания: {event.get('companyName', 'Не указано')}\n"
            message += f"👥 Участников: {event.get('registrationsCount', 0)}\n\n"

            if event_id:
                button_text = f"❌ Отменить запись: {event_name[:25]}{'...' if len(event_name) > 25 else ''}"
                keyboard_buttons.append([InlineKeyboardButton(button_text, callback_data=f"cancel_{event_id}")])

        keyboard = InlineKeyboardMarkup(keyboard_buttons) if keyboard_buttons else None
        return message, keyboard