import asyncio
import logging
from datetime import datetime
from typing import Optional, Tuple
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
    def get_unapproved_keyboard():
        return ReplyKeyboardMarkup([
            ['Выход'],
            ['Помощь']
        ], resize_keyboard=True)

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
        elif role_lower in ['admin', 'dean', 'decanat', 'деканат', 'deanery']:
            return ReplyKeyboardMarkup([
                ['Компании', 'Пользователи'],
                ['Мой профиль', 'Выход'],
                ['Помощь']
            ], resize_keyboard=True)
        else:
            return ReplyKeyboardMarkup([['/start']], resize_keyboard=True)

    @staticmethod
    def get_admin_companies_keyboard():
        return ReplyKeyboardMarkup([
            ['Создать компанию', 'Просмотр компаний'],
            ['Просмотр всех событий', 'Принять менеджера'],
            ['⬅️ Назад']
        ], resize_keyboard=True)

    @staticmethod
    def get_admin_users_keyboard():
        return ReplyKeyboardMarkup([
            ['Просмотр всех пользователей', 'Ожидают подтверждения'],
            ['⬅️ Назад']
        ], resize_keyboard=True)

    @staticmethod
    def get_logout_confirmation_keyboard():
        return ReplyKeyboardMarkup([
            ['Да, выйти', 'Нет, остаться']
        ], one_time_keyboard=True, resize_keyboard=True)

    @staticmethod
    def format_events_list(events: list) -> Tuple[str, Optional[InlineKeyboardMarkup]]:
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
    def format_registered_events_list(events: list) -> Tuple[str, Optional[InlineKeyboardMarkup]]:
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
    def format_manager_events_list(events: list) -> Tuple[str, Optional[InlineKeyboardMarkup]]:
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

    @staticmethod
    def format_users_list(users: list) -> Tuple[str, Optional[InlineKeyboardMarkup]]:
        if not users:
            return "👥 Пользователи не найдены.", None

        message = "👥 **Пользователи:**\n\n"
        for i, u in enumerate(users, 1):
            role = u.get('role', '—')
            is_approved = u.get('isApproved', False)
            status_icon = '✅' if is_approved else '⏳'
            message += f"**{i}. {u.get('name', 'Без имени')}** ({u.get('email', '—')})\n"
            message += f"🔖 Роль: {role}\n"
            if str(role).lower() == 'manager' and u.get('companyName'):
                message += f"🏢 Компания: {u.get('companyName')}\n"
            message += f"Статус: {status_icon}\n\n"

        return message, None

    @staticmethod
    def format_pending_users(users: list) -> Tuple[str, Optional[InlineKeyboardMarkup]]:
        if not users:
            return "⏳ Ожидающих подтверждения нет.", None

        message = "⏳ **Ожидают подтверждения:**\n\n"
        buttons: list[list[InlineKeyboardButton]] = []
        for i, u in enumerate(users, 1):
            role = u.get('role', '—')
            message += f"**{i}. {u.get('name', 'Без имени')}** ({u.get('email', '—')})\n"
            message += f"🔖 Роль: {role}\n"
            if str(role).lower() == 'manager' and u.get('companyName'):
                message += f"🏢 Компания: {u.get('companyName')}\n"
            message += "\n"

            uid = u.get('id', '')
            email = u.get('email', '')
            if uid and email:
                buttons.append([InlineKeyboardButton(email, callback_data=f"user_{uid}")])

        keyboard = InlineKeyboardMarkup(buttons) if buttons else None
        return message, keyboard

    @staticmethod
    def format_user_detail(user: dict) -> Tuple[str, InlineKeyboardMarkup]:
        role = user.get('role', '—')
        is_approved = user.get('isApproved', False)
        status_icon = '✅' if is_approved else '⏳'
        created_at = user.get('createdAt', '')
        # Reuse dt formatter from above
        def _fmt(dt_str: str) -> str:
            try:
                if not dt_str:
                    return 'Не указано'
                s = dt_str.strip()
                if s.endswith('Z'):
                    s = s[:-1] + '+00:00'
                if 'T' in s and ('+' not in s and '-' not in s.split('T')[-1]):
                    s = s + '+00:00'
                if 'T' in s:
                    date_part, time_part = s.split('T', 1)
                    tz_part = ''
                    if '+' in time_part:
                        time_main, tz_tail = time_part.split('+', 1)
                        tz_part = '+' + tz_tail
                    elif '-' in time_part and time_part.count('-') == 1 and ':' in time_part.split('-')[-1]:
                        time_main, tz_tail = time_part.split('-', 1)
                        tz_part = '-' + tz_tail
                    else:
                        time_main = time_part
                    if '.' in time_main:
                        t_head, frac = time_main.split('.', 1)
                        frac = ''.join(ch for ch in frac if ch.isdigit())[:6]
                        time_main = f"{t_head}.{frac}"
                    s = f"{date_part}T{time_main}{tz_part}"
                dt = datetime.fromisoformat(s)
                return dt.strftime('%d.%m.%Y %H:%M')
            except Exception as err:
                logger.warning(f"Error parsing user createdAt '{dt_str}': {err}")
                return dt_str or 'Не указано'

        message = (
            f"👤 **Пользователь:** {user.get('name', 'Без имени')}\n"
            f"📧 {user.get('email', '—')}\n"
            f"🔖 Роль: {role}\n"
            + (f"🏢 Компания: {user.get('companyName')}\n" if str(role).lower() == 'manager' and user.get('companyName') else '') +
            f"Статус: {status_icon}\n"
            f"🗓 Создан: {_fmt(created_at)}"
        )

        uid = user.get('id', '')
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton('✅ Подтвердить', callback_data=f'approve_{uid}')],
            [InlineKeyboardButton('❌ Отклонить', callback_data=f'reject_{uid}')]
        ])
        return message, keyboard

    @staticmethod
    def format_companies_list(companies: list) -> Tuple[str, Optional[InlineKeyboardMarkup]]:
        if not companies:
            return "🏢 Компаний пока нет.", None

        message = "🏢 **Компании:**\n\n"
        keyboard_buttons = []

        for i, c in enumerate(companies, 1):
            name = c.get('name', 'Без названия')
            managers_count = c.get('managersCount', 0)
            events_count = c.get('eventsCount', 0)
            company_id = c.get('id', '')

            message += f"**{i}. {name}**\n"
            message += f"👤 Менеджеров: {managers_count}\n"
            message += f"📅 Ивентов: {events_count}\n\n"

            if company_id:
                btn_text = f"ℹ️ Подробно: {name[:30]}{'...' if len(name) > 30 else ''}"
                keyboard_buttons.append([InlineKeyboardButton(btn_text, callback_data=f"company_{company_id}")])

        keyboard = InlineKeyboardMarkup(keyboard_buttons) if keyboard_buttons else None
        return message, keyboard

    @staticmethod
    def format_company_detail(company: dict) -> str:
        name = company.get('name', 'Без названия')
        managers = company.get('managers', []) or []
        events_list = company.get('events', []) or []

        message = f"🏢 **Компания: {name}**\n\n"

        # Managers
        if managers:
            message += "👤 **Менеджеры:**\n"
            for manager in managers:
                manager_name = manager.get('name', 'Без имени')
                manager_email = manager.get('email', '—')
                is_approved = manager.get('isApproved', False)
                status_icon = '✅' if is_approved else '⏳'
                message += f"{status_icon} {manager_name} — {manager_email}\n"
        else:
            message += "👤 **Менеджеры:** Не указаны\n"

        message += "\n"

        def _format_dt(dt_str: str) -> str:
            try:
                if not dt_str:
                    return 'Не указано'
                s = dt_str.strip()
                # Normalize Zulu
                if s.endswith('Z'):
                    s = s[:-1] + '+00:00'
                # Ensure timezone present; if not, assume +00:00
                if 'T' in s and ('+' not in s and '-' not in s.split('T')[-1]):
                    s = s + '+00:00'
                # Limit fractional seconds to max 6 digits
                if 'T' in s:
                    date_part, time_part = s.split('T', 1)
                    if '+' in time_part:
                        time_main, tz_part = time_part.split('+', 1)
                        tz_part = '+' + tz_part
                    elif '-' in time_part and time_part.count('-') == 1 and ':' in time_part.split('-')[-1]:
                        # timezone negative
                        time_main, tz_tail = time_part.split('-', 1)
                        tz_part = '-' + tz_tail
                    else:
                        time_main, tz_part = time_part, ''
                    if '.' in time_main:
                        t_head, frac = time_main.split('.', 1)
                        frac = ''.join(ch for ch in frac if ch.isdigit())[:6]
                        time_main = f"{t_head}.{frac}"
                    s = f"{date_part}T{time_main}{tz_part}"
                dt_obj = datetime.fromisoformat(s)
                return dt_obj.strftime('%d.%m.%Y %H:%M')
            except Exception as err:
                logger.warning(f"Error parsing company date '{dt_str}': {err}")
                return dt_str or 'Не указано'

        # Events
        if events_list:
            message += "📅 **События компании:**\n\n"
            for i, event_item in enumerate(events_list, 1):
                formatted_event_date = _format_dt(event_item.get('dateTime', ''))
                formatted_deadline = _format_dt(event_item.get('registrationDeadline', ''))

                message += f"**{i}. {event_item.get('name', 'Без названия')}**\n"
                message += f"📝 Описание: {event_item.get('description', 'Не указано')}\n"
                message += f"📅 Дата проведения: {formatted_event_date}\n"
                message += f"⏰ Дедлайн: {formatted_deadline}\n"
                message += f"👤 Менеджер: {event_item.get('managerName', 'Не указано')}\n"
                message += f"👥 Зарегистрировано: {event_item.get('registrationsCount', 0)}\n\n"
        else:
            message += "📅 **События компании:** Пока нет\n"

        return message

    @staticmethod
    def prompt_all_events_paging() -> ReplyKeyboardMarkup:
        return ReplyKeyboardMarkup([
            ['Отмена']
        ], resize_keyboard=True, one_time_keyboard=True, input_field_placeholder='Введите: количество и номер страницы (например: 10 1)')

    @staticmethod
    def format_all_events_with_participants(data: dict) -> Tuple[str, Optional[InlineKeyboardMarkup]]:
        events = data.get('events', []) or []
        total_count = data.get('totalCount', 0)
        page_number = data.get('pageNumber', 1)
        page_size = data.get('pageSize', 10)
        total_pages = data.get('totalPages', 1)

        def _fmt(dt_str: str) -> str:
            try:
                if not dt_str:
                    return 'Не указано'
                s = dt_str.strip()
                if s.endswith('Z'):
                    s = s[:-1] + '+00:00'
                if 'T' in s and ('+' not in s and '-' not in s.split('T')[-1]):
                    s = s + '+00:00'
                if 'T' in s:
                    date_part, time_part = s.split('T', 1)
                    tz_part = ''
                    if '+' in time_part:
                        time_main, tz_tail = time_part.split('+', 1)
                        tz_part = '+' + tz_tail
                    elif '-' in time_part and time_part.count('-') == 1 and ':' in time_part.split('-')[-1]:
                        time_main, tz_tail = time_part.split('-', 1)
                        tz_part = '-' + tz_tail
                    else:
                        time_main = time_part
                    if '.' in time_main:
                        t_head, frac = time_main.split('.', 1)
                        frac = ''.join(ch for ch in frac if ch.isdigit())[:6]
                        time_main = f"{t_head}.{frac}"
                    s = f"{date_part}T{time_main}{tz_part}"
                dt = datetime.fromisoformat(s)
                return dt.strftime('%d.%m.%Y %H:%M')
            except Exception as err:
                logger.warning(f"Error parsing all-events date '{dt_str}': {err}")
                return dt_str or 'Не указано'

        message = "📚 **Все события (с участниками):**\n\n"
        for i, ev in enumerate(events, 1):
            message += f"**{i}. {ev.get('name', 'Без названия')}**\n"
            message += f"📝 Описание: {ev.get('description', 'Не указано')}\n"
            message += f"📍 Локация: {ev.get('location', 'Не указано')}\n"
            message += f"⏰ Дедлайн регистрации: {_fmt(ev.get('registrationDeadline', ''))}\n"
            message += f"📅 Время проведения: {_fmt(ev.get('dateTime', ''))}\n"
            message += f"🏢 Компания: {ev.get('companyName', 'Не указано')}\n"
            message += f"📧 Менеджер: {ev.get('managerEmail', 'Не указано')}\n"
            participants = ev.get('participants', []) or []
            if participants:
                message += "👥 Участники:\n"
                for p in participants:
                    message += f"- {p.get('studentName', '—')} — {p.get('studentEmail', '—')} — {_fmt(p.get('registrationDate', ''))}\n"
            else:
                message += "👥 Участники: пока нет\n"
            message += "\n"

        message += f"Всего: {total_count} | Страница: {page_number}/{total_pages} | На странице: {page_size}"

        return message, None