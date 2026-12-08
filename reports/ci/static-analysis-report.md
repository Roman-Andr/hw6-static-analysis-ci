# Отчёт статического анализа (фактическая часть)

- Время формирования: 2026-12-13 00:49:44 UTC
- Репозиторий: [Roman-Andr/hw6-static-analysis-ci](https://github.com/Roman-Andr/hw6-static-analysis-ci)
- Событие: `push`, ветка/ref: `main`
- Коммит: [`62c0cbf6ef9d`](https://github.com/Roman-Andr/hw6-static-analysis-ci/commit/62c0cbf6ef9d018b04497bdeff6f8da97dbb5978)
- Запуск: [static-analysis #3 (attempt 1)](https://github.com/Roman-Andr/hw6-static-analysis-ci/actions/runs/49047369198)
- Runner: Linux X64

**Итог:** ✅ Все шаги завершились с кодом 0.

## Сводка

| Шаг | Команда | Код | Результат |
|---|---|---|---|
| [1. black — форматирование](#1-black) | `black --check --diff .` | 0 | ✅ пройдено |
| [2. flake8 — стиль и базовые ошибки (src)](#2-flake8) | `flake8 --extend-ignore=CCR001 src` | 0 | ✅ пройдено |
| [3. flake8-cognitive-complexity — когнитивная сложность (src)](#3-cognitive) | `flake8 --select=CCR001 --max-cognitive-complexity=7 src` | 0 | ✅ пройдено |
| [4. pyrefly — проверка типов](#4-pyrefly) | `pyrefly check` | 0 | ✅ пройдено |
| [5. vulture — мёртвый код (src)](#5-vulture) | `vulture src vulture_whitelist.py` | 0 | ✅ пройдено |
| [6. bandit — уязвимости (src)](#6-bandit) | `bandit -r src` | 0 | ✅ пройдено |
| [7. pytest — тесты](#7-pytest) | `pytest -v` | 0 | ✅ пройдено |
| [8. vulture — мёртвый код (tests, дополнительно)](#8-vulture-tests) | `vulture tests vulture_whitelist_tests.py` | 0 | ✅ пройдено |
| [9. bandit — уязвимости (tests, дополнительно)](#9-bandit-tests) | `bandit -c bandit_tests.yaml -r tests` | 0 | ✅ пройдено |

## Версии инструментов

| Инструмент | Версия |
|---|---|
| python | `Python 3.12.16` |
| black | `black, 26.12.0 (compiled: yes)` |
| flake8 | `7.5.0 (flake8_cognitive_complexity: 0.1.0, mccabe: 0.7.0, pycodestyle: 2.15.0,` |
| pyrefly | `pyrefly 1.5.2` |
| vulture | `vulture 2.16` |
| bandit | `bandit 1.9.4` |
| pytest | `pytest 8.1.1` |
| java | `openjdk version "21.0.13.1" 2026-11-17 LTS` |

<a id="1-black"></a>

## 1. black — форматирование

Команда: `black --check --diff .`

Код возврата: **0** — ✅ пройдено

Консольный вывод:

```text
All done! ✨ 🍰 ✨
22 files would be left unchanged.
```

<a id="2-flake8"></a>

## 2. flake8 — стиль и базовые ошибки (src)

Команда: `flake8 --extend-ignore=CCR001 src`

Код возврата: **0** — ✅ пройдено

Консольный вывод:

```text
(пустой вывод)
```

<a id="3-cognitive"></a>

## 3. flake8-cognitive-complexity — когнитивная сложность (src)

Команда: `flake8 --select=CCR001 --max-cognitive-complexity=7 src`

Код возврата: **0** — ✅ пройдено

Консольный вывод:

```text
(пустой вывод)
```

<a id="4-pyrefly"></a>

## 4. pyrefly — проверка типов

Команда: `pyrefly check`

Код возврата: **0** — ✅ пройдено

Консольный вывод:

```text
 INFO Checking project configured at `/home/runner/work/hw6-static-analysis-ci/hw6-static-analysis-ci/pyrefly.toml`
 INFO 0 errors
```

<a id="5-vulture"></a>

## 5. vulture — мёртвый код (src)

Команда: `vulture src vulture_whitelist.py`

Код возврата: **0** — ✅ пройдено

Консольный вывод:

```text
(пустой вывод)
```

<a id="6-bandit"></a>

## 6. bandit — уязвимости (src)

Команда: `bandit -r src`

Код возврата: **0** — ✅ пройдено

Консольный вывод:

```text
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: None
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	running on Python 3.12.16
Run started:2026-12-13 00:49:34.528022+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 665
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 0

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):
```

<a id="7-pytest"></a>

## 7. pytest — тесты

Команда: `pytest -v`

Код возврата: **0** — ✅ пройдено

Консольный вывод:

```text
============================= test session starts ==============================
platform linux -- Python 3.12.16, pytest-8.1.1, pluggy-1.7.0 -- /opt/hostedtoolcache/Python/3.12.16/x64/bin/python
cachedir: .pytest_cache
rootdir: /home/runner/work/hw6-static-analysis-ci/hw6-static-analysis-ci
configfile: pytest.ini
testpaths: tests
plugins: platformdirs-4.14.10
collecting ... collected 113 items

tests/ru/hse/client/TestAccountManagerRegressions.py::TestAccountManagerRegressions::test_register_and_logout_with_session_zero PASSED [  0%]
tests/ru/hse/client/TestAccountManagerRegressions.py::TestAccountManagerRegressions::test_register_unexpected_server_code_is_incorrect_response PASSED [  1%]
tests/ru/hse/client/TestApiClient.py::TestApiClient::test_requests_use_timeout_and_tls_check[<lambda>-/account/withdraw] PASSED [  2%]
tests/ru/hse/client/TestApiClient.py::TestApiClient::test_requests_use_timeout_and_tls_check[<lambda>-/account/deposit] PASSED [  3%]
tests/ru/hse/client/TestApiClient.py::TestApiClient::test_requests_use_timeout_and_tls_check[<lambda>-/account/balance] PASSED [  4%]
tests/ru/hse/client/TestApiClient.py::TestApiClient::test_requests_use_timeout_and_tls_check[<lambda>-/register] PASSED [  5%]
tests/ru/hse/client/TestApiClient.py::TestApiClient::test_requests_use_timeout_and_tls_check[<lambda>-/login] PASSED [  6%]
tests/ru/hse/client/TestApiClient.py::TestApiClient::test_requests_use_timeout_and_tls_check[<lambda>-/account/logout] PASSED [  7%]
tests/ru/hse/client/TestApiClient.py::TestApiClient::test_withdraw_parses_server_answer PASSED [  7%]
tests/ru/hse/client/TestApiClient.py::TestApiClient::test_connection_error PASSED [  8%]
tests/ru/hse/client/TestApiClient.py::TestApiClient::test_http_error_is_undefined_error PASSED [  9%]
tests/ru/hse/client/TestApiClient.py::TestApiClient::test_ping_success_first_attempt PASSED [ 10%]
tests/ru/hse/client/TestApiClient.py::TestApiClient::test_ping_retries_then_success PASSED [ 11%]
tests/ru/hse/client/TestApiClient.py::TestApiClient::test_ping_gives_up_after_retries PASSED [ 12%]
tests/ru/hse/client/TestApiClient.py::TestApiClient::test_ping_negative_retry_count_makes_one_attempt PASSED [ 13%]
tests/ru/hse/client/TestApiClient.py::TestApiClient::test_client_rejects_url_with_data_source PASSED [ 14%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_from_string_reads_server_session PASSED [ 15%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_from_string_reads_server_balance PASSED [ 15%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_to_result_string_matches_server_format[1-0|2|rO0ABXNyAA5qYXZhLmxhbmcuTG9uZzuL5JDMjyPfAgABSgAFdmFsdWV4cgAQamF2YS5sYW5nLk51bWJlcoaslR0LlOCLAgAAeHAAAAAAAAAAAQ==] PASSED [ 16%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_to_result_string_matches_server_format[2.5-0|2|rO0ABXNyABBqYXZhLmxhbmcuRG91YmxlgLPCSilr+wQCAAFEAAV2YWx1ZXhyABBqYXZhLmxhbmcuTnVtYmVyhqyVHQuU4IsCAAB4cEAEAAAAAAAA] PASSED [ 17%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_round_trip[0] PASSED [ 18%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_round_trip[-7] PASSED [ 19%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_round_trip[9223372036854775807] PASSED [ 20%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_round_trip[0.0] PASSED [ 21%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_round_trip[-1.25] PASSED [ 22%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_round_trip[1e+300] PASSED [ 23%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_round_trip[text|with|bars] PASSED [ 23%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_round_trip_nested_response PASSED [ 24%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_round_trip_nan PASSED [ 25%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_to_result_string_rejects_unsupported_body[True] PASSED [ 26%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_to_result_string_rejects_unsupported_body[body1] PASSED [ 27%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_to_result_string_rejects_unsupported_body[9223372036854775808] PASSED [ 28%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_from_string_malformed_is_undefined_error[] PASSED [ 29%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_from_string_malformed_is_undefined_error[abc] PASSED [ 30%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_from_string_malformed_is_undefined_error[-1] PASSED [ 30%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_from_string_malformed_is_undefined_error[0|1] PASSED [ 31%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_from_string_malformed_is_undefined_error[0|x|body] PASSED [ 32%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_from_string_malformed_is_undefined_error[0|9|body] PASSED [ 33%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_from_string_malformed_is_undefined_error[0|2|not-base64] PASSED [ 34%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_from_string_code_only PASSED [ 35%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_str_with_body PASSED [ 36%]
tests/ru/hse/client/TestOperationResponse.py::TestOperationResponse::test_str_without_body PASSED [ 37%]
tests/ru/hse/client/TestServerClientSystem.py::TestServerClientSystem::test_client_register_success PASSED [ 38%]
tests/ru/hse/client/TestServerClientSystem.py::TestServerClientSystem::test_client_login_success PASSED [ 38%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_login_success PASSED [ 39%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_call_login_invalid_credentials PASSED [ 40%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_call_login_already_logged_remote PASSED [ 41%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_call_login_already_logged_local PASSED [ 42%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_logout_success PASSED [ 43%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_logout_not_logged_remote PASSED [ 44%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_logout_not_logged_local PASSED [ 45%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_account_manager_init_null_argument_first PASSED [ 46%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_account_manager_init_null_argument_second PASSED [ 46%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_account_manager_init_null_argument_both PASSED [ 47%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_login_null_argument_first PASSED [ 48%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_login_null_argument_second PASSED [ 49%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_logout_null_account PASSED [ 50%]
tests/ru/hse/client/TestServerlessAccountManagerAuth.py::TestServerlessAccountManagerAuth::test_logout_incorrect_session PASSED [ 51%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_deposit_no_source PASSED [ 52%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_deposit_success PASSED [ 53%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_deposit_exceptions[2] PASSED [ 53%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_deposit_exceptions[11] PASSED [ 54%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_deposit_exceptions[5] PASSED [ 55%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_withdraw_no_source PASSED [ 56%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_withdraw_no_money PASSED [ 57%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_withdraw_success PASSED [ 58%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_withdraw_exceptions[2] PASSED [ 59%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_withdraw_exceptions[11] PASSED [ 60%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_withdraw_exceptions[5] PASSED [ 61%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_get_balance_no_source PASSED [ 61%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_get_balance_success PASSED [ 62%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_get_balance_exceptions[2] PASSED [ 63%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_get_balance_exceptions[11] PASSED [ 64%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_get_balance_exceptions[5] PASSED [ 65%]
tests/ru/hse/client/TestServerlessAccountModuleData.py::TestServerlessAccountModuleData::test_account_get_login PASSED [ 66%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_login_correct_success PASSED [ 67%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_login_exceptions[11] PASSED [ 68%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_login_exceptions[3] PASSED [ 69%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_login_exceptions[1] PASSED [ 69%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_logout_login_correct_success PASSED [ 70%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_login_login_already_logged PASSED [ 71%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_logout_not_logged_remote PASSED [ 72%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_logout_not_logged_local PASSED [ 73%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_logout_logged_success PASSED [ 74%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_logout_exceptions[11] PASSED [ 75%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_logout_exceptions[5] PASSED [ 76%]
tests/ru/hse/client/TestServerlessClientIntegrationAuth.py::TestServerlessClientIntegrationAuth::test_client_double_logout_logged_success PASSED [ 76%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_get_balance_correct_success PASSED [ 77%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_get_balance_local_not_logged_exceptions PASSED [ 78%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_get_balance_exceptions[2] PASSED [ 79%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_get_balance_exceptions[11] PASSED [ 80%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_get_balance_exceptions[5] PASSED [ 81%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_correct_success PASSED [ 82%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_correct_get_balance_test_success PASSED [ 83%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_local_not_logged_exception PASSED [ 84%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_not_logged_exception_get_balance PASSED [ 84%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_exceptions[2] PASSED [ 85%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_exceptions[11] PASSED [ 86%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_exceptions[5] PASSED [ 87%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_exceptions_get_balance[2] PASSED [ 88%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_exceptions_get_balance[11] PASSED [ 89%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_deposit_exceptions_get_balance[5] PASSED [ 90%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_withdraw_no_money PASSED [ 91%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_withdraw_successful PASSED [ 92%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_withdraw_correct_balance_success PASSED [ 92%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_withdraw_not_logged_exception PASSED [ 93%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_withdraw_not_logged_get_balance PASSED [ 94%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_withdraw_exceptions[2] PASSED [ 95%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_withdraw_exceptions[11] PASSED [ 96%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_withdraw_exceptions[5] PASSED [ 97%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_withdraw_exceptions_get_balance[2] PASSED [ 98%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_withdraw_exceptions_get_balance[11] PASSED [ 99%]
tests/ru/hse/client/TestServerlessClientIntegrationData.py::TestServerlessClientIntegrationData::test_client_withdraw_exceptions_get_balance[5] PASSED [100%]

============================= 113 passed in 8.73s ==============================
```

<a id="8-vulture-tests"></a>

## 8. vulture — мёртвый код (tests, дополнительно)

Команда: `vulture tests vulture_whitelist_tests.py`

Код возврата: **0** — ✅ пройдено

Консольный вывод:

```text
(пустой вывод)
```

<a id="9-bandit-tests"></a>

## 9. bandit — уязвимости (tests, дополнительно)

Команда: `bandit -c bandit_tests.yaml -r tests`

Код возврата: **0** — ✅ пройдено

Консольный вывод:

```text
[main]	INFO	profile include tests: None
[main]	INFO	profile exclude tests: B105,B101
[main]	INFO	cli include tests: None
[main]	INFO	cli exclude tests: None
[main]	INFO	using config: bandit_tests.yaml
[main]	INFO	running on Python 3.12.16
Run started:2026-12-13 00:49:44.144564+00:00

Test results:
	No issues identified.

Code scanned:
	Total lines of code: 1502
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 2

Run metrics:
	Total issues (by severity):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
	Total issues (by confidence):
		Undefined: 0
		Low: 0
		Medium: 0
		High: 0
Files skipped (0):
```
