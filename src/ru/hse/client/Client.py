from typing import Optional, Union

from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.AccountManager import AccountManager
from ru.hse.client.ApiClient import ApiClient

# Коды ошибок, которые каждая операция пробрасывает как OperationException.
# Остальные ошибки только выводятся.
_REGISTER_ERRORS = frozenset(
    {
        OperationResponse.NULL_ARGUMENT,
        OperationResponse.ALREADY_INITIATED,
        OperationResponse.UNDEFINED_ERROR,
        OperationResponse.CONNECTION_ERROR,
    }
)
_LOGIN_ERRORS = frozenset(
    {
        OperationResponse.NULL_ARGUMENT,
        OperationResponse.UNDEFINED_ERROR,
        OperationResponse.CONNECTION_ERROR,
        OperationResponse.ALREADY_LOGGED,
        OperationResponse.NO_USER_INCORRECT_PASSWORD,
    }
)
_LOGOUT_ERRORS = frozenset(
    {
        OperationResponse.UNDEFINED_ERROR,
        OperationResponse.NULL_ARGUMENT,
        OperationResponse.NOT_LOGGED,
        OperationResponse.INCORRECT_SESSION,
        OperationResponse.CONNECTION_ERROR,
    }
)


class Client:
    def __init__(
        self,
        auth_source: Union[str, IAuthorizationSource, None],
        data_source: Optional[IAccountDataSource],
    ) -> None:
        if isinstance(auth_source, str):
            # Адрес сервера: ApiClient служит обоими источниками.
            if data_source is not None:
                raise TypeError("data_source must be None when a server URL is given")
            base_api_client = ApiClient(auth_source)
            self.account_manager = AccountManager(base_api_client, base_api_client)
        else:
            self.account_manager = AccountManager(auth_source, data_source)

    def register(
        self, login: Optional[str], password: Optional[str]
    ) -> Optional[Account]:
        size = len(self.account_manager.get_exceptions())
        account = self.account_manager.register(login, password)
        if account is None:
            self._raise_new_exceptions(size, _REGISTER_ERRORS)
        return account

    def login(self, login: Optional[str], password: Optional[str]) -> Optional[Account]:
        size = len(self.account_manager.get_exceptions())
        account = self.account_manager.login(login, password)
        if account is None:
            self._raise_new_exceptions(size, _LOGIN_ERRORS)
        return account

    def logout(self, account: Optional[Account]) -> bool:
        size = len(self.account_manager.get_exceptions())
        result = self.account_manager.logout(account)
        if not result:
            self._raise_new_exceptions(size, _LOGOUT_ERRORS)
        return result

    @staticmethod
    def get_balance(account: Account) -> float:
        return Client._result_or_raise(account.get_balance())

    @staticmethod
    def withdraw(account: Account, amount: float) -> float:
        return Client._result_or_raise(account.withdraw(amount))

    @staticmethod
    def deposit(account: Account, amount: float) -> float:
        return Client._result_or_raise(account.deposit(amount))

    def _raise_new_exceptions(self, size: int, fatal_codes: frozenset[int]) -> None:
        """Пробрасывает первую новую ошибку из fatal_codes, остальные выводит."""
        for oe in self.account_manager.get_exceptions()[size:]:
            if oe.response.code in fatal_codes:
                raise oe
            print(oe)

    @staticmethod
    def _result_or_raise(response: OperationResponse) -> float:
        if response.code == OperationResponse.SUCCEED:
            return response.body
        if response.code != OperationResponse.INCORRECT_RESPONSE:
            raise OperationException(response)
        print(response)
        return float("nan")
