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
                ['Мой профиль', 'Выход'],
                ['Помощь']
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

    @staticmethod
    def format_manager_events_list(events: list) -> tuple[str, InlineKeyboardMarkup]:
        if not events:
            return "📅 У вас пока нет созданных мероприятий.", None

        message = "📅 **Ваши мероприятия:**\n\n"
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
                logger.warning(f"Error parsing manager event date '{event_date}': {e}")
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
                logger.warning(f"Error parsing manager event deadline '{registration_deadline}': {e}")
                formatted_deadline = registration_deadline or 'Не указано'

            event_name = event.get('name', 'Без названия')
            event_id = event.get('id', '')
            description = event.get('description', 'Не указано')
            location = event.get('location', 'Не указано')
            company_name = event.get('companyName', 'Не указано')
            registrations_count = event.get('registrationsCount', 0)
            
            message += f"**{i}. {event_name}**\n"
            message += f"📝 Описание: {description[:100]}{'...' if len(description) > 100 else ''}\n"
            message += f"📅 Дата проведения: {formatted_event_date}\n"
            message += f"📍 Локация: {location}\n"
            message += f"⏰ Дедлайн регистрации: {formatted_deadline}\n"
            message += f"🏢 Компания: {company_name}\n"
            message += f"👥 Зарегистрировано: {registrations_count}\n\n"

            if event_id:
                button_text = f"📋 Детали: {event_name[:30]}{'...' if len(event_name) > 30 else ''}"
                keyboard_buttons.append([InlineKeyboardButton(button_text, callback_data=f"manager_event_{event_id}")])

        keyboard = InlineKeyboardMarkup(keyboard_buttons) if keyboard_buttons else None
        return message, keyboard

    @staticmethod
    def format_manager_event_detail(event: dict) -> str:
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
            logger.warning(f"Error parsing event detail date '{event_date}': {e}")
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
            logger.warning(f"Error parsing event detail deadline '{registration_deadline}': {e}")
            formatted_deadline = registration_deadline or 'Не указано'

        event_name = event.get('name', 'Без названия')
        description = event.get('description', 'Не указано')
        location = event.get('location', 'Не указано')
        company_name = event.get('companyName', 'Не указано')
        registrations_count = event.get('registrationsCount', 0)
        participants = event.get('participants', [])
        
        message = f"📋 **Детали мероприятия: {event_name}**\n\n"
        message += f"📝 **Описание:** {description}\n"
        message += f"📅 **Дата проведения:** {formatted_event_date}\n"
        message += f"📍 **Локация:** {location}\n"
        message += f"⏰ **Дедлайн регистрации:** {formatted_deadline}\n"
        message += f"🏢 **Компания:** {company_name}\n"
        message += f"👥 **Зарегистрировано участников:** {registrations_count}\n\n"
        
        if participants:
            message += "👥 **Участники:**\n"
            for i, participant in enumerate(participants, 1):
                participant_name = participant.get('studentName', 'Не указано')
                participant_email = participant.get('studentEmail', 'Не указано')
                registration_date = participant.get('registrationDate', '')
                is_approved = participant.get('isApproved', False)
                
                try:
                    if registration_date:
                        if registration_date.endswith('Z'):
                            registration_date = registration_date[:-1] + '+00:00'
                        elif '.' in registration_date and '+' not in registration_date and 'Z' not in registration_date:
                            registration_date = registration_date + '+00:00'
                        reg_dt = datetime.fromisoformat(registration_date)
                        formatted_reg_date = reg_dt.strftime('%d.%m.%Y %H:%M')
                    else:
                        formatted_reg_date = 'Не указано'
                except Exception as e:
                    logger.warning(f"Error parsing participant registration date '{registration_date}': {e}")
                    formatted_reg_date = registration_date or 'Не указано'
                
                status_icon = "✅" if is_approved else "⏳"
                message += f"{i}. {status_icon} **{participant_name}**\n"
                message += f"   📧 {participant_email}\n"
                message += f"   📅 Регистрация: {formatted_reg_date}\n\n"
        else:
            message += "👥 **Участники:** Пока нет зарегистрированных участников\n"
        
        return message

    @staticmethod
    def get_event_management_keyboard(event_id: str) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup([
            [InlineKeyboardButton("✏️ Изменить мероприятие", callback_data=f"edit_event_{event_id}")],
            [InlineKeyboardButton("🗑️ Удалить мероприятие", callback_data=f"delete_event_{event_id}")],
            [InlineKeyboardButton("🔙 Назад к списку", callback_data="back_to_events")]
        ])