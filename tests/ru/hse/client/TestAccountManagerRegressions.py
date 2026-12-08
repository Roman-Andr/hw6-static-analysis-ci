"""Regression tests for the AccountManager fixes (see REPORT.md)."""

from unittest import mock

from ru.hse.client.AccountManager import AccountManager
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse


class TestAccountManagerRegressions:
    def setup_method(self):
        self.data_source = mock.create_autospec(IAccountDataSource)
        self.auth_source = mock.create_autospec(IAuthorizationSource)
        self.manager = AccountManager(self.auth_source, self.data_source)

    def test_register_and_logout_with_session_zero(self):
        # A fresh server numbers sessions from 0. Before the fix call_register
        # checked `if answer and ...` and call_logout `if not session`, so
        # session 0 was taken for an error.
        self.auth_source.register.return_value = OperationResponse(
            OperationResponse.SUCCEED, 0
        )
        self.auth_source.logout.return_value = OperationResponse(
            OperationResponse.SUCCEED, None
        )

        account = self.manager.register("user", "somePassword")

        assert account is not None
        assert account.active_session == 0
        assert self.manager.logout(account) is True
        self.auth_source.logout.assert_called_once_with("user", 0)
        assert self.manager.get_exceptions() == []

    def test_register_unexpected_server_code_is_incorrect_response(self):
        # call_register passes ALREADY_INITIATED through; register then takes the
        # `case _` branch. Before the fix that branch called
        # OperationException(code, response) and raised TypeError.
        server_answer = OperationResponse(OperationResponse.ALREADY_INITIATED, None)
        self.auth_source.register.return_value = server_answer

        account = self.manager.register("user", "somePassword")

        assert account is None
        [exception] = self.manager.get_exceptions()
        assert exception.response.code == OperationResponse.INCORRECT_RESPONSE
        assert exception.response.body is server_answer
