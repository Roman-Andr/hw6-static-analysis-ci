"""Regression tests for the OperationResponse fixes (see REPORT.md)."""

import math

import pytest

from ru.hse.OperationResponse import OperationResponse

# Answers of the real server (HomeTask04Java.jar), captured with curl:
# session number 1 (java.lang.Long) after /register and balance 2.5
# (java.lang.Double) after /account/deposit.
SERVER_SESSION_1 = (
    "0|2|rO0ABXNyAA5qYXZhLmxhbmcuTG9uZzuL5JDMjyPfAgABSgAFdmFsdWV4cgAQamF2YS5sYW5n"
    "Lk51bWJlcoaslR0LlOCLAgAAeHAAAAAAAAAAAQ=="
)
SERVER_BALANCE_2_5 = (
    "0|2|rO0ABXNyABBqYXZhLmxhbmcuRG91YmxlgLPCSilr+wQCAAFEAAV2YWx1ZXhyABBqYXZhLmxh"
    "bmcuTnVtYmVyhqyVHQuU4IsCAAB4cEAEAAAAAAAA"
)


class TestOperationResponse:
    def test_from_string_reads_server_session(self):
        response = OperationResponse.from_string(SERVER_SESSION_1)

        assert response.code == OperationResponse.SUCCEED
        assert response.body == 1

    def test_from_string_reads_server_balance(self):
        response = OperationResponse.from_string(SERVER_BALANCE_2_5)

        assert response.code == OperationResponse.SUCCEED
        assert response.body == 2.5

    @pytest.mark.parametrize(
        "body, expected",
        [(1, SERVER_SESSION_1), (2.5, SERVER_BALANCE_2_5)],
    )
    def test_to_result_string_matches_server_format(self, body, expected):
        # Before the fix the body was serialized with pickle, which neither the
        # Java server nor from_string (javaobj) can read.
        response = OperationResponse(OperationResponse.SUCCEED, body)

        assert response.to_result_string() == expected

    @pytest.mark.parametrize(
        "body",
        [0, -7, 2**63 - 1, 0.0, -1.25, 1e300, "text|with|bars"],
    )
    def test_round_trip(self, body):
        original = OperationResponse(OperationResponse.NO_MONEY, body)

        restored = OperationResponse.from_string(original.to_result_string())

        assert restored.code == OperationResponse.NO_MONEY
        assert restored.body == body
        assert type(restored.body) is type(body)

    def test_round_trip_nested_response(self):
        inner = OperationResponse(OperationResponse.SUCCEED, 3.5)
        original = OperationResponse(OperationResponse.INCORRECT_RESPONSE, inner)

        restored = OperationResponse.from_string(original.to_result_string())

        assert restored.code == OperationResponse.INCORRECT_RESPONSE
        assert restored.body.code == OperationResponse.SUCCEED
        assert restored.body.body == 3.5

    def test_round_trip_nan(self):
        original = OperationResponse(OperationResponse.SUCCEED, float("nan"))

        restored = OperationResponse.from_string(original.to_result_string())

        assert math.isnan(restored.body)

    @pytest.mark.parametrize("body", [True, [1], 2**63])
    def test_to_result_string_rejects_unsupported_body(self, body):
        with pytest.raises(RuntimeError, match="Serialization error"):
            OperationResponse(OperationResponse.SUCCEED, body).to_result_string()

    @pytest.mark.parametrize(
        "string", ["", "abc", "-1", "0|1", "0|x|body", "0|9|body", "0|2|not-base64"]
    )
    def test_from_string_malformed_is_undefined_error(self, string):
        response = OperationResponse.from_string(string)

        assert response.code == OperationResponse.UNDEFINED_ERROR
        assert response.body == string

    def test_from_string_code_only(self):
        response = OperationResponse.from_string("2")

        assert response.code == OperationResponse.NOT_LOGGED
        assert response.body is None

    def test_str_with_body(self):
        # Before the fix __str__ ended with `return sb()` and raised TypeError.
        response = OperationResponse(OperationResponse.NO_MONEY, 1.5)

        assert str(response) == "NOT ENOUGH MONEYS ON BALANCE[1.5]"

    def test_str_without_body(self):
        assert str(OperationResponse.NOT_LOGGED_RESPONSE) == "NOT LOGGED"
