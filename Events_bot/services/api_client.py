import logging
import requests
from config import API_BASE_URL, REQUEST_TIMEOUT

logger = logging.getLogger(__name__)


class APIClient:
    @staticmethod
    async def login_user(email: str, password: str) -> dict:
        try:
            payload = {"email": email, "password": password}
            logger.info(f"Login attempt for: {email}")

            response = requests.post(f"{API_BASE_URL}/api/Auth/login", json=payload, timeout=REQUEST_TIMEOUT)

            logger.info(f"Login response status: {response.status_code}")
            logger.info(f"Login response: {response.text}")

            if response.status_code == 200:
                logger.info(f"Login successful for {email}")
                return {"success": True, "data": response.json()}
            else:
                logger.warning(f"Login failed: {response.status_code}")
                return {"success": False, "error": f"Ошибка авторизации: {response.status_code}",
                        "details": response.text}

        except requests.exceptions.RequestException as e:
            logger.error(f"Login error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def register_user(user_data: dict) -> dict:
        try:
            payload = {
                "name": user_data['name'],
                "email": user_data['email'],
                "password": user_data['password'],
                "role": user_data['role'],
                "telegramId": user_data['telegram_id']
            }
            # If Manager, pass company name when provided
            if str(user_data.get('role', '')).lower() == 'manager' and user_data.get('companyName'):
                payload["companyName"] = user_data['companyName']

            logger.info(f"Registration attempt: {payload}")

            response = requests.post(f"{API_BASE_URL}/api/Auth/register", json=payload, timeout=REQUEST_TIMEOUT)

            logger.info(f"Register response status: {response.status_code}")
            logger.info(f"Register response: {response.text}")

            if response.status_code in [200, 201]:
                response_data = response.json()
                return {"success": True, "token": response_data.get('token')}
            else:
                return {"success": False, "error": f"Ошибка регистрации: {response.status_code}",
                        "details": response.text}

        except requests.exceptions.RequestException as e:
            logger.error(f"Registration error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def get_user_profile(token: str) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            logger.info(f"Getting profile with token: {token[:20]}...")

            response = requests.get(f"{API_BASE_URL}/api/Auth/profile", headers=headers, timeout=REQUEST_TIMEOUT)

            logger.info(f"Profile response status: {response.status_code}")
            if response.status_code != 200:
                logger.warning(f"Profile response: {response.text}")

            if response.status_code == 200:
                return {"success": True, "profile": response.json()}
            else:
                return {"success": False, "error": f"Ошибка получения профиля: {response.status_code}"}

        except requests.exceptions.RequestException as e:
            logger.error(f"Profile error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def logout_user(token: str) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            logger.info(f"Logout attempt with token: {token[:20]}...")

            response = requests.post(f"{API_BASE_URL}/api/Auth/logout", headers=headers, timeout=REQUEST_TIMEOUT)

            logger.info(f"Logout response status: {response.status_code}")
            logger.info(f"Logout response: {response.text}")

            if response.status_code == 200:
                logger.info("Logout successful")
                return {"success": True}
            else:
                return {"success": False, "error": f"Ошибка выхода: {response.status_code}", "details": response.text}

        except requests.exceptions.RequestException as e:
            logger.error(f"Logout error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def get_available_events(token: str) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            logger.info(f"Getting available events with token: {token[:20]}...")

            response = requests.get(f"{API_BASE_URL}/api/Students/events/available", headers=headers, timeout=REQUEST_TIMEOUT)

            logger.info(f"Available events response status: {response.status_code}")
            if response.status_code != 200:
                logger.warning(f"Available events response: {response.text}")

            if response.status_code == 200:
                events = response.json()
                logger.info(f"Retrieved {len(events)} available events")
                return {"success": True, "events": events}
            else:
                return {"success": False, "error": f"Ошибка получения мероприятий: {response.status_code}", "details": response.text}

        except requests.exceptions.RequestException as e:
            logger.error(f"Available events error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def register_for_event(token: str, event_id: str) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            logger.info(f"Registering for event {event_id} with token: {token[:20]}...")

            response = requests.post(f"{API_BASE_URL}/api/Students/events/{event_id}/register", headers=headers, timeout=REQUEST_TIMEOUT)

            logger.info(f"Event registration response status: {response.status_code}")
            logger.info(f"Event registration response: {response.text}")

            if response.status_code in [200, 201]:
                logger.info(f"Successfully registered for event {event_id}")
                return {"success": True}
            else:
                return {"success": False, "error": f"Ошибка регистрации: {response.status_code}", "details": response.text}

        except requests.exceptions.RequestException as e:
            logger.error(f"Event registration error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def get_registered_events(token: str) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            logger.info(f"Getting registered events with token: {token[:20]}...")

            response = requests.get(f"{API_BASE_URL}/api/Students/events/registered", headers=headers, timeout=REQUEST_TIMEOUT)

            logger.info(f"Registered events response status: {response.status_code}")
            if response.status_code != 200:
                logger.warning(f"Registered events response: {response.text}")

            if response.status_code == 200:
                events = response.json()
                logger.info(f"Retrieved {len(events)} registered events")
                return {"success": True, "events": events}
            else:
                return {"success": False, "error": f"Ошибка получения записей: {response.status_code}", "details": response.text}

        except requests.exceptions.RequestException as e:
            logger.error(f"Registered events error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def cancel_event_registration(token: str, event_id: str) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            logger.info(f"Canceling registration for event {event_id} with token: {token[:20]}...")

            response = requests.delete(f"{API_BASE_URL}/api/Students/events/{event_id}/register", headers=headers, timeout=REQUEST_TIMEOUT)

            logger.info(f"Cancel registration response status: {response.status_code}")
            logger.info(f"Cancel registration response: {response.text}")

            if response.status_code in [200, 204]:
                logger.info(f"Successfully canceled registration for event {event_id}")
                return {"success": True}
            else:
                return {"success": False, "error": f"Ошибка отмены регистрации: {response.status_code}", "details": response.text}

        except requests.exceptions.RequestException as e:
            logger.error(f"Cancel registration error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def create_manager_event(token: str, event_data: dict) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            payload = {
                "name": event_data.get("name"),
                "description": event_data.get("description"),
                "dateTime": event_data.get("dateTime"),
                "location": event_data.get("location"),
                "registrationDeadline": event_data.get("registrationDeadline")
            }

            logger.info(f"Creating event payload: {payload}")

            response = requests.post(
                f"{API_BASE_URL}/api/Managers/events",
                json=payload,
                headers=headers,
                timeout=REQUEST_TIMEOUT
            )

            logger.info(f"Create event response status: {response.status_code}")
            logger.info(f"Create event response: {response.text}")

            if response.status_code in [200, 201]:
                try:
                    data = response.json()
                except Exception:
                    data = None
                return {"success": True, "data": data}
            else:
                return {"success": False, "error": f"Ошибка создания мероприятия: {response.status_code}", "details": response.text}

        except requests.exceptions.RequestException as e:
            logger.error(f"Create event error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def get_manager_events(token: str) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            logger.info(f"Getting manager events with token: {token[:20]}...")

            response = requests.get(f"{API_BASE_URL}/api/Managers/events", headers=headers, timeout=REQUEST_TIMEOUT)

            logger.info(f"Manager events response status: {response.status_code}")
            if response.status_code != 200:
                logger.warning(f"Manager events response: {response.text}")

            if response.status_code == 200:
                events = response.json()
                logger.info(f"Retrieved {len(events)} manager events")
                return {"success": True, "events": events}
            else:
                return {"success": False, "error": f"Ошибка получения мероприятий: {response.status_code}", "details": response.text}

        except requests.exceptions.RequestException as e:
            logger.error(f"Manager events error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def get_manager_event_detail(token: str, event_id: str) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            logger.info(f"Getting manager event detail {event_id} with token: {token[:20]}...")

            response = requests.get(f"{API_BASE_URL}/api/Managers/events/{event_id}", headers=headers, timeout=REQUEST_TIMEOUT)

            logger.info(f"Manager event detail response status: {response.status_code}")
            if response.status_code != 200:
                logger.warning(f"Manager event detail response: {response.text}")

            if response.status_code == 200:
                event = response.json()
                logger.info(f"Retrieved event detail for {event_id}")
                return {"success": True, "event": event}
            else:
                return {"success": False, "error": f"Ошибка получения деталей мероприятия: {response.status_code}", "details": response.text}

        except requests.exceptions.RequestException as e:
            logger.error(f"Manager event detail error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def update_manager_event(token: str, event_id: str, event_data: dict) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            payload = {
                "name": event_data.get("name"),
                "description": event_data.get("description"),
                "dateTime": event_data.get("dateTime"),
                "location": event_data.get("location"),
                "registrationDeadline": event_data.get("registrationDeadline")
            }

            logger.info(f"Updating event {event_id} with payload: {payload}")

            response = requests.put(
                f"{API_BASE_URL}/api/Managers/events/{event_id}",
                json=payload,
                headers=headers,
                timeout=REQUEST_TIMEOUT
            )

            logger.info(f"Update event response status: {response.status_code}")
            logger.info(f"Update event response: {response.text}")

            if response.status_code in [200, 204]:
                try:
                    data = response.json()
                except Exception:
                    data = None
                return {"success": True, "data": data}
            else:
                return {"success": False, "error": f"Ошибка обновления мероприятия: {response.status_code}", "details": response.text}

        except requests.exceptions.RequestException as e:
            logger.error(f"Update event error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def delete_manager_event(token: str, event_id: str) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            logger.info(f"Deleting event {event_id} with token: {token[:20]}...")

            response = requests.delete(f"{API_BASE_URL}/api/Managers/events/{event_id}", headers=headers, timeout=REQUEST_TIMEOUT)

            logger.info(f"Delete event response status: {response.status_code}")
            logger.info(f"Delete event response: {response.text}")

            if response.status_code in [200, 204]:
                logger.info(f"Successfully deleted event {event_id}")
                return {"success": True}
            else:
                return {"success": False, "error": f"Ошибка удаления мероприятия: {response.status_code}", "details": response.text}

        except requests.exceptions.RequestException as e:
            logger.error(f"Delete event error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def create_company(token: str, name: str) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            payload = {"name": name}
            logger.info(f"Creating company with payload: {payload}")

            response = requests.post(
                f"{API_BASE_URL}/api/Companies",
                json=payload,
                headers=headers,
                timeout=REQUEST_TIMEOUT
            )

            logger.info(f"Create company status: {response.status_code}")
            logger.info(f"Create company response: {response.text}")

            if response.status_code in [200, 201]:
                data = None
                try:
                    data = response.json()
                except Exception:
                    pass
                return {"success": True, "data": data}
            else:
                return {"success": False, "error": f"Ошибка создания компании: {response.status_code}", "details": response.text}

        except requests.exceptions.RequestException as e:
            logger.error(f"Create company error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def get_companies(token: str) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            logger.info("Getting companies list...")

            response = requests.get(f"{API_BASE_URL}/api/Companies", headers=headers, timeout=REQUEST_TIMEOUT)

            logger.info(f"Companies list status: {response.status_code}")
            if response.status_code == 200:
                companies = response.json()
                logger.info(f"Retrieved {len(companies)} companies")
                return {"success": True, "companies": companies}
            else:
                return {"success": False, "error": f"Ошибка получения компаний: {response.status_code}", "details": response.text}

        except requests.exceptions.RequestException as e:
            logger.error(f"Get companies error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def get_company_detail(token: str, company_id: str) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            logger.info(f"Getting company detail {company_id}...")

            response = requests.get(f"{API_BASE_URL}/api/Companies/{company_id}", headers=headers, timeout=REQUEST_TIMEOUT)

            logger.info(f"Company detail status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                return {"success": True, "company": data}
            else:
                return {"success": False, "error": f"Ошибка получения компании: {response.status_code}", "details": response.text}

        except requests.exceptions.RequestException as e:
            logger.error(f"Get company detail error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def get_all_events_with_participants(token: str, page_number: int = 1, page_size: int = 10) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            params = {
                "pageNumber": page_number,
                "pageSize": page_size
            }

            logger.info(f"Getting all events with participants page={page_number} size={page_size}...")

            response = requests.get(
                f"{API_BASE_URL}/api/Users/events/all-with-participants",
                headers=headers,
                params=params,
                timeout=REQUEST_TIMEOUT
            )

            logger.info(f"All events status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                return {"success": True, "data": data}
            else:
                return {"success": False, "error": f"Ошибка получения всех событий: {response.status_code}", "details": response.text}

        except requests.exceptions.RequestException as e:
            logger.error(f"Get all events error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def get_users(token: str) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            response = requests.get(f"{API_BASE_URL}/api/Users", headers=headers, timeout=REQUEST_TIMEOUT)
            logger.info(f"Users list status: {response.status_code}")
            if response.status_code == 200:
                return {"success": True, "users": response.json()}
            else:
                return {"success": False, "error": f"Ошибка получения пользователей: {response.status_code}", "details": response.text}
        except requests.exceptions.RequestException as e:
            logger.error(f"Get users error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def get_pending_users(token: str) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }

            response = requests.get(f"{API_BASE_URL}/api/Users/pending", headers=headers, timeout=REQUEST_TIMEOUT)
            logger.info(f"Pending users status: {response.status_code}")
            if response.status_code == 200:
                return {"success": True, "users": response.json()}
            else:
                return {"success": False, "error": f"Ошибка получения ожидающих подтверждения: {response.status_code}", "details": response.text}
        except requests.exceptions.RequestException as e:
            logger.error(f"Get pending users error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def approve_user(token: str, user_id: str) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
            response = requests.post(f"{API_BASE_URL}/api/Users/{user_id}/approve", headers=headers, timeout=REQUEST_TIMEOUT)
            logger.info(f"Approve user status: {response.status_code}")
            if response.status_code in [200, 204]:
                return {"success": True}
            else:
                return {"success": False, "error": f"Ошибка подтверждения пользователя: {response.status_code}", "details": response.text}
        except requests.exceptions.RequestException as e:
            logger.error(f"Approve user error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}

    @staticmethod
    async def reject_user(token: str, user_id: str) -> dict:
        try:
            headers = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json",
                "Accept": "application/json"
            }
            response = requests.post(f"{API_BASE_URL}/api/Users/{user_id}/reject", headers=headers, timeout=REQUEST_TIMEOUT)
            logger.info(f"Reject user status: {response.status_code}")
            if response.status_code in [200, 204]:
                return {"success": True}
            else:
                return {"success": False, "error": f"Ошибка отклонения пользователя: {response.status_code}", "details": response.text}
        except requests.exceptions.RequestException as e:
            logger.error(f"Reject user error: {e}")
            return {"success": False, "error": "Ошибка соединения с сервером"}