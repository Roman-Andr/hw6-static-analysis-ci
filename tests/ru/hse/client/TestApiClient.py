"""Regression tests for the ApiClient fixes (see REPORT.md).

requests is replaced with stubs, so no server is needed.
"""

from unittest import mock

import pytest
import requests

from ru.hse.OperationResponse import OperationResponse
from ru.hse.client import ApiClient as api_module
from ru.hse.client.ApiClient import ApiClient
from ru.hse.client.Client import Client

URL = "http://localhost:7000"


def _http_answer(text):
    answer = mock.Mock()
    answer.text = text
    answer.raise_for_status.return_value = None
    return answer


@pytest.fixture
def post():
    with mock.patch.object(api_module.requests, "post") as stub:
        yield stub


@pytest.fixture
def head():
    with mock.patch.object(api_module.requests, "head") as stub:
        yield stub


class TestApiClient:
    @pytest.mark.parametrize(
        "call, path",
        [
            (lambda c: c.withdraw("user", 1, 2.5), "/account/withdraw"),
            (lambda c: c.deposit("user", 1, 2.5), "/account/deposit"),
            (lambda c: c.get_balance("user", 1), "/account/balance"),
            (lambda c: c.register("user", "pwd"), "/register"),
            (lambda c: c.login("user", "pwd"), "/login"),
            (lambda c: c.logout("user", 1), "/account/logout"),
        ],
    )
    def test_requests_use_timeout_and_tls_check(self, post, call, path):
        post.return_value = _http_answer("2")

        response = call(ApiClient(URL))

        assert response.code == OperationResponse.NOT_LOGGED
        post.assert_called_once()
        assert post.call_args.args == (URL + path,)
        assert post.call_args.kwargs["timeout"] == api_module.REQUEST_TIMEOUT_S
        assert "verify" not in post.call_args.kwargs

    def test_withdraw_parses_server_answer(self, post):
        # Before the fix withdraw referenced the undefined name `timeout`, so
        # every successful withdraw turned into UNDEFINED_ERROR.
        post.return_value = _http_answer("0|1|done")

        response = ApiClient(URL).withdraw("user", 1, 2.5)

        assert response.code == OperationResponse.SUCCEED
        assert response.body == "done"
        assert post.call_args.kwargs["json"] == {
            "login": "user",
            "session": 1,
            "amount": 2.5,
        }

    def test_connection_error(self, post):
        post.side_effect = requests.ConnectionError("refused")

        response = ApiClient(URL).get_balance("user", 1)

        assert response.code == OperationResponse.CONNECTION_ERROR

    def test_http_error_is_undefined_error(self, post):
        answer = _http_answer("")
        answer.raise_for_status.side_effect = requests.HTTPError("404")
        post.return_value = answer

        response = ApiClient(URL).get_balance("user", 1)

        assert response.code == OperationResponse.UNDEFINED_ERROR

    def test_ping_success_first_attempt(self, head):
        assert ApiClient(URL).ping("localhost:7000", 3) is True
        head.assert_called_once_with(
            "http://localhost:7000", timeout=api_module.REQUEST_TIMEOUT_S
        )

    def test_ping_retries_then_success(self, head):
        head.side_effect = [requests.ConnectionError(), requests.Timeout(), None]

        assert ApiClient(URL).ping(URL, 2) is True
        assert head.call_count == 3

    def test_ping_gives_up_after_retries(self, head):
        head.side_effect = requests.ConnectionError()

        assert ApiClient(URL).ping(URL, 2) is False
        assert head.call_count == 3

    def test_ping_negative_retry_count_makes_one_attempt(self, head):
        head.side_effect = requests.ConnectionError()

        assert ApiClient(URL).ping(URL, -5) is False
        assert head.call_count == 1

    def test_client_rejects_url_with_data_source(self):
        with pytest.raises(TypeError):
            Client(URL, mock.Mock())
