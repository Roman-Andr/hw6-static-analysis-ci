"""Whitelist for `vulture src vulture_whitelist.py`.

Only names that vulture reports as unused although they are part of the public
API are listed here. Every entry is explained in REPORT.md (vulture section).
The file is not executed by vulture, but it is valid Python with real imports,
so a renamed or deleted name breaks it visibly.
"""

from ru.hse.client.ApiClient import ApiClient
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse

# Interface method of IAuthorizationSource and its HTTP implementation. The
# client itself never calls it; it is public API for callers of the library
# (covered by tests/ru/hse/client/TestApiClient.py).
IAuthorizationSource.ping
ApiClient.ping

# Predefined responses that mirror the constants of the Java OperationResponse.
# The client uses only CONNECTION_ERROR_RESPONSE, NOT_LOGGED_RESPONSE and
# INCORRECT_SESSION_RESPONSE; the rest are kept as public constants.
OperationResponse.ACCOUNT_MANAGER_RESPONSE
OperationResponse.NO_USER_INCORRECT_PASSWORD_RESPONSE
OperationResponse.UNDEFINED_ERROR_RESPONSE
OperationResponse.SUCCEED_RESPONSE
OperationResponse.NO_MONEY_RESPONSE
OperationResponse.ENCODING_ERROR_RESPONSE
OperationResponse.ALREADY_INITIATED_RESPONSE
OperationResponse.NULL_ARGUMENT_EXCEPTION
