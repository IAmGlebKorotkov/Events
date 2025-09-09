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