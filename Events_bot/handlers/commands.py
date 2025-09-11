import logging
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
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

            # Admin main menu
            if text == 'Компании':
                logger.info("Admin: companies submenu")
                await MessageService.send_with_retry(
                    update,
                    '🏢 Раздел компании',
                    reply_markup=MessageService.get_admin_companies_keyboard()
                )
                return None

            if text == 'Создать компанию':
                logger.info("Admin: create company flow start")
                context.user_data['create_company'] = {'step': 'name'}
                await MessageService.send_with_retry(
                    update,
                    '🆕 Введите название новой компании:',
                    reply_markup=MessageService.get_cancel_keyboard()
                )
                return None

            if context.user_data.get('create_company'):
                flow = context.user_data['create_company']
                if flow.get('step') == 'name':
                    company_name = text.strip()
                    if not company_name:
                        await MessageService.send_with_retry(update, '⚠️ Название не может быть пустым. Введите еще раз:')
                        return None

                    if 'auth_token' not in context.user_data:
                        await MessageService.send_with_retry(
                            update,
                            '❌ Вы не авторизованы. Используйте /start для входа.',
                            reply_markup=MessageService.get_start_keyboard()
                        )
                        context.user_data.pop('create_company', None)
                        return None

                    token = context.user_data['auth_token']
                    await MessageService.send_with_retry(update, '🔄 Создаем компанию...')
                    result = await APIClient.create_company(token, company_name)

                    if result['success']:
                        await MessageService.send_with_retry(
                            update,
                            '✅ Компания создана!',
                            reply_markup=MessageService.get_admin_companies_keyboard()
                        )
                    else:
                        error_msg = result.get('error', 'Неизвестная ошибка')
                        details = result.get('details', '')
                        text_err = f'❌ {error_msg}'
                        if details:
                            text_err += f"\nДетали: {details}"
                        await MessageService.send_with_retry(
                            update,
                            text_err,
                            reply_markup=MessageService.get_admin_companies_keyboard()
                        )

                    context.user_data.pop('create_company', None)
                    return None

            if text == 'Просмотр компаний':
                logger.info("Admin: list companies")
                if 'auth_token' not in context.user_data:
                    await MessageService.send_with_retry(
                        update,
                        '❌ Вы не авторизованы. Используйте /start для входа.',
                        reply_markup=MessageService.get_start_keyboard()
                    )
                    return None

                token = context.user_data['auth_token']
                await MessageService.send_with_retry(update, '🔄 Загружаем список компаний...')
                companies_result = await APIClient.get_companies(token)

                if companies_result['success']:
                    companies = companies_result['companies']
                    formatted, keyboard = MessageService.format_companies_list(companies)
                    await MessageService.send_with_retry(
                        update,
                        formatted,
                        parse_mode='Markdown',
                        reply_markup=keyboard
                    )
                else:
                    error_msg = companies_result.get('error', 'Неизвестная ошибка')
                    details = companies_result.get('details', '')
                    text_err = f'❌ {error_msg}'
                    if details:
                        text_err += f"\nДетали: {details}"
                    await MessageService.send_with_retry(
                        update,
                        text_err,
                        reply_markup=MessageService.get_admin_companies_keyboard()
                    )
                return None

            if text == 'Просмотр всех событий':
                logger.info("Admin: prompt all events paging")
                context.user_data['all_events'] = {'step': 'await_paging'}
                await MessageService.send_with_retry(
                    update,
                    'Введите два числа: количество на странице и номер страницы (например: 10 1)',
                    reply_markup=MessageService.prompt_all_events_paging()
                )
                return None

            if context.user_data.get('all_events'):
                flow = context.user_data['all_events']
                if flow.get('step') == 'await_paging':
                    parts = text.replace(',', ' ').split()
                    if len(parts) != 2 or not all(part.isdigit() for part in parts):
                        await MessageService.send_with_retry(
                            update,
                            '⚠️ Формат: два числа. Пример: 10 1. Введите еще раз:',
                            reply_markup=MessageService.prompt_all_events_paging()
                        )
                        return None

                    page_size = int(parts[0])
                    page_number = int(parts[1])
                    page_size = max(1, min(page_size, 50))
                    page_number = max(1, page_number)

                    if 'auth_token' not in context.user_data:
                        await MessageService.send_with_retry(
                            update,
                            '❌ Вы не авторизованы. Используйте /start для входа.',
                            reply_markup=MessageService.get_start_keyboard()
                        )
                        context.user_data.pop('all_events', None)
                        return None

                    token = context.user_data['auth_token']
                    await MessageService.send_with_retry(update, '🔄 Загружаем события...')
                    result = await APIClient.get_all_events_with_participants(token, page_number, page_size)

                    if result['success']:
                        formatted, keyboard = MessageService.format_all_events_with_participants(result['data'])
                        await MessageService.send_with_retry(
                            update,
                            formatted,
                            parse_mode='Markdown',
                            reply_markup=keyboard
                        )
                    else:
                        error_msg = result.get('error', 'Неизвестная ошибка')
                        details = result.get('details', '')
                        text_err = f'❌ {error_msg}'
                        if details:
                            text_err += f"\nДетали: {details}"
                        await MessageService.send_with_retry(
                            update,
                            text_err,
                            reply_markup=MessageService.get_admin_companies_keyboard()
                        )

                    context.user_data.pop('all_events', None)
                    return None

            if text == 'Пользователи':
                logger.info("Admin: users submenu")
                await MessageService.send_with_retry(
                    update,
                    '👥 Раздел пользователи',
                    reply_markup=MessageService.get_admin_users_keyboard()
                )
                return None

            if text == 'Просмотр всех пользователей':
                logger.info("Admin: list all users")
                if 'auth_token' not in context.user_data:
                    await MessageService.send_with_retry(
                        update,
                        '❌ Вы не авторизованы. Используйте /start для входа.',
                        reply_markup=MessageService.get_start_keyboard()
                    )
                    return None

                token = context.user_data['auth_token']
                await MessageService.send_with_retry(update, '🔄 Загружаем пользователей...')
                result = await APIClient.get_users(token)
                if result['success']:
                    users = result['users']
                    formatted, keyboard = MessageService.format_users_list(users)
                    await MessageService.send_with_retry(update, formatted, parse_mode='Markdown', reply_markup=keyboard)
                else:
                    error_msg = result.get('error', 'Неизвестная ошибка')
                    details = result.get('details', '')
                    text_err = f'❌ {error_msg}'
                    if details:
                        text_err += f"\nДетали: {details}"
                    await MessageService.send_with_retry(update, text_err, reply_markup=MessageService.get_admin_users_keyboard())
                return None

            if text == 'Ожидают подтверждения':
                logger.info("Admin: list pending users")
                if 'auth_token' not in context.user_data:
                    await MessageService.send_with_retry(
                        update,
                        '❌ Вы не авторизованы. Используйте /start для входа.',
                        reply_markup=MessageService.get_start_keyboard()
                    )
                    return None

                token = context.user_data['auth_token']
                await MessageService.send_with_retry(update, '🔄 Загружаем ожидающих подтверждения...')
                result = await APIClient.get_pending_users(token)
                if result['success']:
                    users = result['users']
                    formatted, keyboard = MessageService.format_pending_users(users)
                    await MessageService.send_with_retry(update, formatted, parse_mode='Markdown', reply_markup=keyboard)
                else:
                    error_msg = result.get('error', 'Неизвестная ошибка')
                    details = result.get('details', '')
                    text_err = f'❌ {error_msg}'
                    if details:
                        text_err += f"\nДетали: {details}"
                    await MessageService.send_with_retry(update, text_err, reply_markup=MessageService.get_admin_users_keyboard())
                return None

            # Admin submenus navigation back
            if text == '⬅️ Назад':
                role = 'admin'
                await MessageService.send_with_retry(
                    update,
                    'Возврат в главное меню администратора',
                    reply_markup=MessageService.get_main_keyboard(role)
                )
                return None

            if text == 'Мои мероприятия':
                logger.info(f"Manager events button pressed: '{text}'")
                await CommandHandlers.show_manager_events(update, context)
                return None

            # Manager flow: edit event step-by-step
            if context.user_data.get('edit_event'):
                flow = context.user_data['edit_event']
                step = flow.get('step')
                event_id = flow.get('event_id')

                # Collect fields in order
                if step == 'name':
                    flow['name'] = text
                    flow['step'] = 'description'
                    await MessageService.send_with_retry(
                        update,
                        'Введите описание мероприятия:'
                    )
                    return None

                if step == 'description':
                    flow['description'] = text
                    flow['step'] = 'dateTime'
                    await MessageService.send_with_retry(
                        update,
                        'Введите дату и время проведения в формате YYYY-MM-DD HH:MM (по местному времени):'
                    )
                    return None

                if step == 'dateTime':
                    # Expect format 'YYYY-MM-DD HH:MM', convert to ISO with seconds and Z
                    raw = text.strip()
                    try:
                        from datetime import datetime
                        dt = datetime.strptime(raw, '%Y-%m-%d %H:%M')
                        iso = dt.isoformat(timespec='seconds') + 'Z'
                    except Exception:
                        await MessageService.send_with_retry(
                            update,
                            '⚠️ Неверный формат. Пример: 2025-09-10 18:30\nПопробуйте еще раз:'
                        )
                        return None
                    flow['dateTime'] = iso
                    flow['step'] = 'location'
                    await MessageService.send_with_retry(
                        update,
                        'Укажите место проведения:'
                    )
                    return None

                if step == 'location':
                    flow['location'] = text
                    flow['step'] = 'registrationDeadline'
                    await MessageService.send_with_retry(
                        update,
                        'Введите дедлайн регистрации в формате YYYY-MM-DD HH:MM:'
                    )
                    return None

                if step == 'registrationDeadline':
                    raw = text.strip()
                    try:
                        from datetime import datetime
                        dt = datetime.strptime(raw, '%Y-%m-%d %H:%M')
                        iso_deadline = dt.isoformat(timespec='seconds') + 'Z'
                    except Exception:
                        await MessageService.send_with_retry(
                            update,
                            '⚠️ Неверный формат. Пример: 2025-09-08 23:59\nПопробуйте еще раз:'
                        )
                        return None

                    flow['registrationDeadline'] = iso_deadline

                    # Ready to submit
                    if 'auth_token' not in context.user_data:
                        await MessageService.send_with_retry(
                            update,
                            '❌ Вы не авторизованы. Используйте /start для входа.',
                            reply_markup=MessageService.get_start_keyboard()
                        )
                        context.user_data.pop('edit_event', None)
                        return None

                    token = context.user_data['auth_token']
                    payload = {
                        'name': flow.get('name'),
                        'description': flow.get('description'),
                        'dateTime': flow.get('dateTime'),
                        'location': flow.get('location'),
                        'registrationDeadline': flow.get('registrationDeadline')
                    }

                    await MessageService.send_with_retry(update, '🔄 Обновляем мероприятие...')

                    result = await APIClient.update_manager_event(token, event_id, payload)
                    if result['success']:
                        await MessageService.send_with_retry(
                            update,
                            '✅ Мероприятие успешно обновлено!',
                            reply_markup=MessageService.get_main_keyboard('manager')
                        )
                    else:
                        error_msg = result.get('error', 'Неизвестная ошибка')
                        details = result.get('details', '')
                        text_err = f'❌ {error_msg}'
                        if details:
                            text_err += f'\nДетали: {details}'
                        await MessageService.send_with_retry(
                            update,
                            text_err,
                            reply_markup=MessageService.get_main_keyboard('manager')
                        )

                    context.user_data.pop('edit_event', None)
                    return None

            # Manager flow: create event step-by-step
            if text == 'Создать мероприятие':
                logger.info("Manager: start create event flow")
                context.user_data['create_event'] = {
                    'step': 'name'
                }
                await MessageService.send_with_retry(
                    update,
                    '🆕 Создание мероприятия\n\nВведите название мероприятия:',
                    reply_markup=MessageService.get_cancel_keyboard()
                )
                return None

            if context.user_data.get('create_event'):
                flow = context.user_data['create_event']
                step = flow.get('step')

                # Collect fields in order
                if step == 'name':
                    flow['name'] = text
                    flow['step'] = 'description'
                    await MessageService.send_with_retry(
                        update,
                        'Введите описание мероприятия:'
                    )
                    return None

                if step == 'description':
                    flow['description'] = text
                    flow['step'] = 'dateTime'
                    await MessageService.send_with_retry(
                        update,
                        'Введите дату и время проведения в формате YYYY-MM-DD HH:MM (по местному времени):'
                    )
                    return None

                if step == 'dateTime':
                    # Expect format 'YYYY-MM-DD HH:MM', convert to ISO with seconds and Z
                    raw = text.strip()
                    try:
                        from datetime import datetime
                        dt = datetime.strptime(raw, '%Y-%m-%d %H:%M')
                        iso = dt.isoformat(timespec='seconds') + 'Z'
                    except Exception:
                        await MessageService.send_with_retry(
                            update,
                            '⚠️ Неверный формат. Пример: 2025-09-10 18:30\nПопробуйте еще раз:'
                        )
                        return None
                    flow['dateTime'] = iso
                    flow['step'] = 'location'
                    await MessageService.send_with_retry(
                        update,
                        'Укажите место проведения:'
                    )
                    return None

                if step == 'location':
                    flow['location'] = text
                    flow['step'] = 'registrationDeadline'
                    await MessageService.send_with_retry(
                        update,
                        'Введите дедлайн регистрации в формате YYYY-MM-DD HH:MM:'
                    )
                    return None

                if step == 'registrationDeadline':
                    raw = text.strip()
                    try:
                        from datetime import datetime
                        dt = datetime.strptime(raw, '%Y-%m-%d %H:%M')
                        iso_deadline = dt.isoformat(timespec='seconds') + 'Z'
                    except Exception:
                        await MessageService.send_with_retry(
                            update,
                            '⚠️ Неверный формат. Пример: 2025-09-08 23:59\nПопробуйте еще раз:'
                        )
                        return None

                    flow['registrationDeadline'] = iso_deadline

                    # Ready to submit
                    if 'auth_token' not in context.user_data:
                        await MessageService.send_with_retry(
                            update,
                            '❌ Вы не авторизованы. Используйте /start для входа.',
                            reply_markup=MessageService.get_start_keyboard()
                        )
                        context.user_data.pop('create_event', None)
                        return None

                    token = context.user_data['auth_token']
                    payload = {
                        'name': flow.get('name'),
                        'description': flow.get('description'),
                        'dateTime': flow.get('dateTime'),
                        'location': flow.get('location'),
                        'registrationDeadline': flow.get('registrationDeadline')
                    }

                    await MessageService.send_with_retry(update, '🔄 Создаем мероприятие...')

                    result = await APIClient.create_manager_event(token, payload)
                    if result['success']:
                        await MessageService.send_with_retry(
                            update,
                            '✅ Мероприятие успешно создано!',
                            reply_markup=MessageService.get_main_keyboard('manager')
                        )
                    else:
                        error_msg = result.get('error', 'Неизвестная ошибка')
                        details = result.get('details', '')
                        text_err = f'❌ {error_msg}'
                        if details:
                            text_err += f'\nДетали: {details}'
                        await MessageService.send_with_retry(
                            update,
                            text_err,
                            reply_markup=MessageService.get_main_keyboard('manager')
                        )

                    context.user_data.pop('create_event', None)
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
            
            elif callback_data.startswith('manager_event_'):
                event_id = callback_data.replace('manager_event_', '')
                await CommandHandlers.show_manager_event_detail_callback(query, context, event_id)
            
            elif callback_data.startswith('company_'):
                company_id = callback_data.replace('company_', '')
                await CommandHandlers.show_company_detail_callback(query, context, company_id)
            
            elif callback_data.startswith('user_'):
                user_id = callback_data.replace('user_', '')
                await CommandHandlers.show_user_detail_callback(query, context, user_id)
            
            elif callback_data.startswith('approve_'):
                user_id = callback_data.replace('approve_', '')
                await CommandHandlers.approve_user_callback(query, context, user_id)
            
            elif callback_data.startswith('reject_'):
                user_id = callback_data.replace('reject_', '')
                await CommandHandlers.reject_user_callback(query, context, user_id)
            
            elif callback_data.startswith('edit_event_'):
                event_id = callback_data.replace('edit_event_', '')
                await CommandHandlers.start_edit_event_callback(query, context, event_id)
            
            elif callback_data.startswith('delete_event_'):
                event_id = callback_data.replace('delete_event_', '')
                await CommandHandlers.confirm_delete_event_callback(query, context, event_id)
            
            elif callback_data == 'back_to_events':
                await CommandHandlers.back_to_events_callback(query, context)
            
            elif callback_data.startswith('confirm_delete_'):
                event_id = callback_data.replace('confirm_delete_', '')
                await CommandHandlers.execute_delete_event_callback(query, context, event_id)
            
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

    @staticmethod
    async def show_manager_events(update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            if 'auth_token' not in context.user_data:
                await MessageService.send_with_retry(
                    update,
                    '❌ Вы не авторизованы. Используйте /start для входа.',
                    reply_markup=MessageService.get_start_keyboard()
                )
                return

            token = context.user_data['auth_token']
            
            await MessageService.send_with_retry(update, "🔄 Загружаем ваши мероприятия...")
            
            events_result = await APIClient.get_manager_events(token)
            
            if events_result['success']:
                events = events_result['events']
                formatted_message, keyboard = MessageService.format_manager_events_list(events)
                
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
                    reply_markup=MessageService.get_main_keyboard('manager')
                )
                
        except Exception as e:
            logger.error(f"Error in show_manager_events: {e}")
            await MessageService.send_with_retry(
                update,
                '⚠️ Ошибка при получении мероприятий. Попробуйте еще раз.',
                reply_markup=MessageService.get_main_keyboard('manager')
            )

    @staticmethod
    async def show_manager_event_detail_callback(query, context: ContextTypes.DEFAULT_TYPE, event_id: str):
        try:
            token = context.user_data['auth_token']
            
            await query.edit_message_text(
                '🔄 Загружаем детали мероприятия...',
                reply_markup=None
            )
            
            event_result = await APIClient.get_manager_event_detail(token, event_id)
            
            if event_result['success']:
                event = event_result['event']
                formatted_message = MessageService.format_manager_event_detail(event)
                event_id = event.get('id', '')
                keyboard = MessageService.get_event_management_keyboard(event_id)
                
                await query.edit_message_text(
                    formatted_message,
                    parse_mode='Markdown',
                    reply_markup=keyboard
                )
            else:
                error_msg = event_result.get('error', 'Неизвестная ошибка')
                details = event_result.get('details', '')
                error_text = f'❌ {error_msg}'
                if details:
                    error_text += f'\nДетали: {details}'
                
                await query.edit_message_text(
                    error_text,
                    reply_markup=None
                )
                
        except Exception as e:
            logger.error(f"Error in show_manager_event_detail_callback: {e}")
            await query.edit_message_text(
                '⚠️ Ошибка при получении деталей мероприятия.',
                reply_markup=None
            )

    @staticmethod
    async def start_edit_event_callback(query, context: ContextTypes.DEFAULT_TYPE, event_id: str):
        try:
            # Get current event data to pre-fill the form
            token = context.user_data['auth_token']
            event_result = await APIClient.get_manager_event_detail(token, event_id)
            
            if event_result['success']:
                event = event_result['event']
                context.user_data['edit_event'] = {
                    'event_id': event_id,
                    'step': 'name',
                    'name': event.get('name', ''),
                    'description': event.get('description', ''),
                    'dateTime': event.get('dateTime', ''),
                    'location': event.get('location', ''),
                    'registrationDeadline': event.get('registrationDeadline', '')
                }
                
                await query.edit_message_text(
                    f'✏️ **Редактирование мероприятия**\n\n'
                    f'Текущее название: {event.get("name", "Не указано")}\n\n'
                    f'Введите новое название мероприятия:',
                    parse_mode='Markdown',
                    reply_markup=None
                )
            else:
                await query.edit_message_text(
                    '❌ Ошибка при получении данных мероприятия.',
                    reply_markup=None
                )
                
        except Exception as e:
            logger.error(f"Error in start_edit_event_callback: {e}")
            await query.edit_message_text(
                '⚠️ Ошибка при начале редактирования.',
                reply_markup=None
            )

    @staticmethod
    async def confirm_delete_event_callback(query, context: ContextTypes.DEFAULT_TYPE, event_id: str):
        try:
            # Get event name for confirmation
            token = context.user_data['auth_token']
            event_result = await APIClient.get_manager_event_detail(token, event_id)
            
            if event_result['success']:
                event = event_result['event']
                event_name = event.get('name', 'это мероприятие')
                
                keyboard = InlineKeyboardMarkup([
                    [InlineKeyboardButton("✅ Да, удалить", callback_data=f"confirm_delete_{event_id}")],
                    [InlineKeyboardButton("❌ Отмена", callback_data=f"manager_event_{event_id}")]
                ])
                
                await query.edit_message_text(
                    f'🗑️ **Подтверждение удаления**\n\n'
                    f'Вы уверены, что хотите удалить мероприятие "{event_name}"?\n\n'
                    f'⚠️ Это действие нельзя отменить!',
                    parse_mode='Markdown',
                    reply_markup=keyboard
                )
            else:
                await query.edit_message_text(
                    '❌ Ошибка при получении данных мероприятия.',
                    reply_markup=None
                )
                
        except Exception as e:
            logger.error(f"Error in confirm_delete_event_callback: {e}")
            await query.edit_message_text(
                '⚠️ Ошибка при подтверждении удаления.',
                reply_markup=None
            )

    @staticmethod
    async def back_to_events_callback(query, context: ContextTypes.DEFAULT_TYPE):
        try:
            token = context.user_data['auth_token']
            events_result = await APIClient.get_manager_events(token)
            
            if events_result['success']:
                events = events_result['events']
                formatted_message, keyboard = MessageService.format_manager_events_list(events)
                
                await query.edit_message_text(
                    formatted_message,
                    parse_mode='Markdown',
                    reply_markup=keyboard
                )
            else:
                error_msg = events_result.get('error', 'Неизвестная ошибка')
                await query.edit_message_text(
                    f'❌ {error_msg}',
                    reply_markup=None
                )
                
        except Exception as e:
            logger.error(f"Error in back_to_events_callback: {e}")
            await query.edit_message_text(
                '⚠️ Ошибка при возврате к списку мероприятий.',
                reply_markup=None
            )

    @staticmethod
    async def execute_delete_event_callback(query, context: ContextTypes.DEFAULT_TYPE, event_id: str):
        try:
            token = context.user_data['auth_token']
            
            await query.edit_message_text(
                '🔄 Удаляем мероприятие...',
                reply_markup=None
            )
            
            delete_result = await APIClient.delete_manager_event(token, event_id)
            
            if delete_result['success']:
                await query.edit_message_text(
                    '✅ Мероприятие успешно удалено!',
                    reply_markup=None
                )
            else:
                error_msg = delete_result.get('error', 'Неизвестная ошибка')
                details = delete_result.get('details', '')
                error_text = f'❌ {error_msg}'
                if details:
                    error_text += f'\nДетали: {details}'
                
                await query.edit_message_text(
                    error_text,
                    reply_markup=None
                )
                
        except Exception as e:
            logger.error(f"Error in execute_delete_event_callback: {e}")
            await query.edit_message_text(
                '⚠️ Ошибка при удалении мероприятия.',
                reply_markup=None
            )

    @staticmethod
    async def show_company_detail_callback(query, context: ContextTypes.DEFAULT_TYPE, company_id: str):
        try:
            token = context.user_data['auth_token']

            await query.edit_message_text(
                '🔄 Загружаем информацию о компании...',
                reply_markup=None
            )
            result = await APIClient.get_company_detail(token, company_id)

            if result['success']:
                company = result['company']
                formatted = MessageService.format_company_detail(company)
                await query.edit_message_text(
                    formatted,
                    parse_mode='Markdown',
                    reply_markup=None
                )
            else:
                error_msg = result.get('error', 'Неизвестная ошибка')
                details = result.get('details', '')
                text_err = f'❌ {error_msg}'
                if details:
                    text_err += f"\nДетали: {details}"
                await query.edit_message_text(
                    text_err,
                    reply_markup=None
                )

        except Exception as e:
            logger.error(f"Error in show_company_detail_callback: {e}")
            await query.edit_message_text(
                '⚠️ Ошибка при получении информации о компании.',
                reply_markup=None
            )

    @staticmethod
    async def show_user_detail_callback(query, context: ContextTypes.DEFAULT_TYPE, user_id: str):
        try:
            token = context.user_data['auth_token']
            # Reuse get_users and pick by id (API did not specify a single-user endpoint)
            result = await APIClient.get_pending_users(token)
            if not result['success']:
                await query.edit_message_text('❌ Не удалось получить пользователя.', reply_markup=None)
                return
            users = result.get('users', [])
            user = next((u for u in users if u.get('id') == user_id), None)
            if not user:
                await query.edit_message_text('❌ Пользователь не найден среди ожидающих.', reply_markup=None)
                return
            formatted, keyboard = MessageService.format_user_detail(user)
            await query.edit_message_text(formatted, parse_mode='Markdown', reply_markup=keyboard)
        except Exception as e:
            logger.error(f"Error in show_user_detail_callback: {e}")
            await query.edit_message_text('⚠️ Ошибка при получении пользователя.', reply_markup=None)

    @staticmethod
    async def approve_user_callback(query, context: ContextTypes.DEFAULT_TYPE, user_id: str):
        try:
            token = context.user_data['auth_token']
            await query.edit_message_text('🔄 Подтверждаем пользователя...', reply_markup=None)
            result = await APIClient.approve_user(token, user_id)
            if result['success']:
                await query.edit_message_text('✅ Пользователь подтвержден.', reply_markup=None)
            else:
                error_msg = result.get('error', 'Неизвестная ошибка')
                details = result.get('details', '')
                text_err = f'❌ {error_msg}'
                if details:
                    text_err += f"\nДетали: {details}"
                await query.edit_message_text(text_err, reply_markup=None)
        except Exception as e:
            logger.error(f"Error in approve_user_callback: {e}")
            await query.edit_message_text('⚠️ Ошибка при подтверждении пользователя.', reply_markup=None)

    @staticmethod
    async def reject_user_callback(query, context: ContextTypes.DEFAULT_TYPE, user_id: str):
        try:
            token = context.user_data['auth_token']
            await query.edit_message_text('🔄 Отклоняем пользователя...', reply_markup=None)
            result = await APIClient.reject_user(token, user_id)
            if result['success']:
                await query.edit_message_text('❌ Пользователь отклонен.', reply_markup=None)
            else:
                error_msg = result.get('error', 'Неизвестная ошибка')
                details = result.get('details', '')
                text_err = f'❌ {error_msg}'
                if details:
                    text_err += f"\nДетали: {details}"
                await query.edit_message_text(text_err, reply_markup=None)
        except Exception as e:
            logger.error(f"Error in reject_user_callback: {e}")
            await query.edit_message_text('⚠️ Ошибка при отклонении пользователя.', reply_markup=None)