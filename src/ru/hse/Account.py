from typing import Callable, Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse

# Запрос к хранилищу: получает хранилище и номер активной сессии.
StorageRequest = Callable[[IAccountDataSource, int], OperationResponse]

# Ошибки хранилища, на которые счёт отвечает типовым ответом без тела.
_ERROR_RESPONSES = {
    OperationResponse.CONNECTION_ERROR: OperationResponse.CONNECTION_ERROR_RESPONSE,
    OperationResponse.NOT_LOGGED: OperationResponse.NOT_LOGGED_RESPONSE,
    OperationResponse.INCORRECT_SESSION: OperationResponse.INCORRECT_SESSION_RESPONSE,
}


class Account:
    # Для каждой операции: какие ошибки хранилища она передаёт дальше и при
    # каких кодах тело ответа — баланс (float). Остальные ответы, кроме
    # UNDEFINED_ERROR, считаются некорректными (INCORRECT_RESPONSE).
    # Наборы повторяют ветки исходных методов; deposit, как и раньше,
    # не выделяет INCORRECT_SESSION.
    _WITHDRAW_ERRORS = frozenset(
        {
            OperationResponse.CONNECTION_ERROR,
            OperationResponse.INCORRECT_SESSION,
            OperationResponse.NOT_LOGGED,
        }
    )
    _WITHDRAW_BALANCE_CODES = frozenset(
        {OperationResponse.SUCCEED, OperationResponse.NO_MONEY}
    )
    _DEPOSIT_ERRORS = frozenset(
        {OperationResponse.CONNECTION_ERROR, OperationResponse.NOT_LOGGED}
    )
    _GET_BALANCE_ERRORS = frozenset(
        {
            OperationResponse.CONNECTION_ERROR,
            OperationResponse.NOT_LOGGED,
            OperationResponse.INCORRECT_SESSION,
        }
    )
    _SUCCEED_ONLY = frozenset({OperationResponse.SUCCEED})

    def __init__(self, login: str) -> None:
        self.storage: Optional[IAccountDataSource] = None
        self.login = login
        self.active_session: Optional[int] = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> Optional[int]:
        return self.active_session

    def withdraw(self, amount: float) -> OperationResponse:
        return self._request(
            lambda storage, session: storage.withdraw(self.login, session, amount),
            self._WITHDRAW_ERRORS,
            self._WITHDRAW_BALANCE_CODES,
        )

    def deposit(self, amount: float) -> OperationResponse:
        return self._request(
            lambda storage, session: storage.deposit(self.login, session, amount),
            self._DEPOSIT_ERRORS,
            self._SUCCEED_ONLY,
        )

    def get_balance(self) -> OperationResponse:
        return self._request(
            lambda storage, session: storage.get_balance(self.login, session),
            self._GET_BALANCE_ERRORS,
            self._SUCCEED_ONLY,
        )

    def init_data_storage(self, accounts_data: IAccountDataSource) -> None:
        self.storage = accounts_data

    def _request(
        self,
        request: StorageRequest,
        error_codes: frozenset[int],
        balance_codes: frozenset[int],
    ) -> OperationResponse:
        if self.storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE
        if self.active_session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE
        response = request(self.storage, self.active_session)
        return self._check_response(response, error_codes, balance_codes)

    @staticmethod
    def _check_response(
        response: OperationResponse,
        error_codes: frozenset[int],
        balance_codes: frozenset[int],
    ) -> OperationResponse:
        if response.code in error_codes:
            return _ERROR_RESPONSES[response.code]
        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        if response.code in balance_codes and isinstance(response.body, float):
            return OperationResponse(response.code, response.body)
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)
