from typing import Any

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse

# Таймаут HTTP-запросов к серверу, с. Без него зависший сервер
# блокирует клиента навсегда.
REQUEST_TIMEOUT_S = 10


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str) -> None:
        self.connection_uri = url

    def withdraw(self, login: str, session: int, amount: float) -> OperationResponse:
        return self._post(
            "/account/withdraw", {"login": login, "session": session, "amount": amount}
        )

    def deposit(self, login: str, session: int, amount: float) -> OperationResponse:
        return self._post(
            "/account/deposit", {"login": login, "session": session, "amount": amount}
        )

    def get_balance(self, login: str, session: int) -> OperationResponse:
        return self._post("/account/balance", {"login": login, "session": session})

    def register(self, login: str, password: str) -> OperationResponse:
        return self._post("/register", {"login": login, "password": password})

    def ping(self, host: str, retry_count: int) -> bool:
        """Проверяет, что HTTP-сервер ``host`` отвечает.

        Делается одна попытка и ещё ``retry_count`` повторов. Любой HTTP-ответ
        означает, что сервер доступен.
        """
        url = host if "://" in host else f"http://{host}"
        for _ in range(1 + max(retry_count, 0)):
            try:
                requests.head(url, timeout=REQUEST_TIMEOUT_S)
            except requests.RequestException:
                continue
            return True
        return False

    def login(self, login: str, password: str) -> OperationResponse:
        return self._post("/login", {"login": login, "password": password})

    def logout(self, login: str, active_session: int) -> OperationResponse:
        return self._post(
            "/account/logout", {"login": login, "session": active_session}
        )

    def _post(self, path: str, json_body: dict[str, Any]) -> OperationResponse:
        headers = {"Content-Type": "application/json"}
        try:
            response = requests.post(
                f"{self.connection_uri}{path}",
                json=json_body,
                headers=headers,
                timeout=REQUEST_TIMEOUT_S,
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except requests.ConnectionError as ce:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(ce))
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))
