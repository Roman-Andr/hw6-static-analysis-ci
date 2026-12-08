# ДЗ 6. Статический анализ и CI — аналитическая часть отчёта

Проект: клиент банковского сервиса из `Task 6.zip` (Python 3.12, пакет `ru.hse`),
сервер — `server/HomeTask04Java.jar`.

| | |
|---|---|
| Репозиторий | <https://github.com/Roman-Andr/hw6-static-analysis-ci> |
| Workflow | [`.github/workflows/static-analysis.yml`](.github/workflows/static-analysis.yml), запускается на `push` и `pull_request` |
| Зелёный прогон (код после исправлений, коммит `62c0cbf`) | [run 48127112303](https://github.com/Roman-Andr/hw6-static-analysis-ci/actions/runs/48127112303): все 9 шагов завершились с кодом 0, 113 тестов прошли |
| Прогон на исходном коде (коммит `0d06510`) | [run 48124520222](https://github.com/Roman-Andr/hw6-static-analysis-ci/actions/runs/48124520222): black — код 123, остальные шаги не запускались |
| Фактическая часть отчёта | artifact `static-analysis-report` каждого прогона (markdown-отчёт + сырой вывод). Его же workflow публикует в Job Summary. Копии лежат в [`reports/ci/`](reports/ci/static-analysis-report.md) и [`reports/ci-before/`](reports/ci-before/static-analysis-report.md) |

## Содержание

1. [Как получены выводы «до» и «после»](#1-как-получены-выводы-до-и-после)
2. [Сводка](#2-сводка)
3. [Workflow и автоматический отчёт](#3-workflow-и-автоматический-отчёт)
4. [Конфигурация анализаторов и все исключения](#4-конфигурация-анализаторов-и-все-исключения)
5. [Блокирующая ошибка: IndentationError](#5-блокирующая-ошибка-indentationerror)
6. [black](#6-black)
7. [flake8](#7-flake8)
8. [flake8-cognitive-complexity](#8-flake8-cognitive-complexity)
9. [pyrefly](#9-pyrefly)
10. [vulture (src)](#10-vulture-src)
11. [bandit (src)](#11-bandit-src)
12. [pytest и новые регрессионные тесты](#12-pytest-и-новые-регрессионные-тесты)
13. [Анализ tests/: vulture и bandit](#13-анализ-tests-vulture-и-bandit)
14. [Найденные дефекты поведения](#14-найденные-дефекты-поведения)
15. [Что сознательно не исправлялось](#15-что-сознательно-не-исправлялось)
16. [Как воспроизвести](#16-как-воспроизвести)

## 1. Как получены выводы «до» и «после»

Все выводы получены одними и теми же командами из workflow. Локальная копия цепочки —
[`scripts/check_all.sh`](scripts/check_all.sh).

| Снимок | Код | Как получен | Где лежит |
|---|---|---|---|
| **before** | исходный проект, коммит `3a41918` (только CRLF → LF) | `scripts/check_all.sh --keep-going`: все 9 шагов, даже после ошибки | [`reports/before/`](reports/before/static-analysis-report.md) |
| **stage1** | `3a41918` + исправлен один отступ (раздел 5) | так же | [`reports/stage1/`](reports/stage1/static-analysis-report.md) |
| **after** | коммит `62c0cbf` | GitHub Actions, run 48127112303 | [`reports/ci/`](reports/ci/static-analysis-report.md) |
| CI на исходном коде | коммит `0d06510` (workflow + исходный код) | GitHub Actions, run 48124520222 | [`reports/ci-before/`](reports/ci-before/static-analysis-report.md) |

Зачем нужен stage1. В исходном коде `AccountManager.py` не разбирается
(`IndentationError`). Из-за этого black, bandit и pytest пропускают файл целиком, а flake8,
pyrefly и vulture выдают ошибки, вызванные только сдвигом отступа. Снимок stage1 показывает
настоящие замечания ко всему коду. Для разбора в разделах 6–13 используется stage1, а
before приводится там, где отличается.

Локальные снимки сделаны в WSL (Python 3.12.16), с теми же версиями инструментов, что в CI
(`requirements-dev.txt`). Абсолютные пути в них заменены на `<project>` и `<python>`.
Скрипт подключает конфиги `vulture_whitelist*.py` и `bandit_tests.yaml`, только если они
существуют. В исходном проекте их нет, поэтому снимок before показывает анализ без
исключений.

## 2. Сводка

Код возврата и число замечаний:

| Шаг | before | stage1 | after (CI) |
|---|---|---|---|
| 1. `black --check --diff .` | 123 — 12 файлов к переформатированию, 1 не разобран | 1 — 13 файлов | **0** — 22 файла без изменений |
| 2. `flake8 --extend-ignore=CCR001 src` | 1 — 56 (в т.ч. E999) | 1 — 84 | **0** — пусто |
| 3. `flake8 --select=CCR001 --max-cognitive-complexity=7 src` | 1 — 4 метода | 1 — 4 метода | **0** — пусто (максимум теперь 5) |
| 4. `pyrefly check` | 1 — 39 ошибок | 1 — 18 ошибок | **0** — `0 errors` |
| 5. `vulture src` | 3 — 39 + ошибка разбора | 3 — 34 | **0** — пусто |
| 6. `bandit -r src` | 1 — 12 (Low 3 / Medium 6 / High 3), 1 файл пропущен | 1 — 16 (Low 7 / Medium 6 / High 3) | **0** — `No issues identified` |
| 7. `pytest -v` | 2 — 4 ошибки сбора | 1 — 60 failed / 11 passed | **0** — 113 passed |
| 8. `vulture tests` (доп.) | 3 — 117 | 3 — 117 | **0** — пусто |
| 9. `bandit -r tests` (доп.) | 1 — 182 (все Low) | 1 — 182 | **0** — `No issues identified`, 2 подавлены `# nosec` с обоснованием |

В коде нет ни одного `# noqa`, `# type: ignore` или `# pragma`. Всего два `# nosec`,
оба в системном тесте (раздел 13.2). Проверка:
`grep -rnE "noqa|type: *ignore|nosec|pragma" src tests`.

## 3. Workflow и автоматический отчёт

[`.github/workflows/static-analysis.yml`](.github/workflows/static-analysis.yml):

- **Триггеры:** `push` и `pull_request`; `permissions: contents: read`.
- **Окружение:** `actions/setup-python` (3.12, кэш pip по `requirements*.txt`) и
  `actions/setup-java` (Temurin 21). Java нужна системному тесту: он запускает настоящий
  сервер.
- **Зависимости:** `pip install -r requirements.txt -r requirements-dev.txt`. Версии всех
  анализаторов закреплены в [`requirements-dev.txt`](requirements-dev.txt), поэтому
  результат не меняется от выхода новых версий.
- **Порядок проверок:** каждая проверка — отдельный шаг, строго в порядке задания:
  black → flake8 → cognitive complexity → pyrefly → vulture → bandit → pytest. После них
  идут дополнительные vulture и bandit по `tests/`. У шагов условие по умолчанию
  (`success()`), поэтому после первой ошибки остальные проверки не запускаются, и job
  завершается с ошибкой.
- **Обёртка шага:** [`scripts/run_check.sh`](scripts/run_check.sh). Она печатает вывод в
  консоль (`tee`), сохраняет его в `reports/raw/<id>.log` и возвращает **код самого
  инструмента** (`${PIPESTATUS[0]}`). Обёртка ничего не подавляет.
- **Отчёт:** шаги `Build markdown report` и `Upload report artifact` выполняются при
  `if: ${{ !cancelled() }}`, то есть и после упавшей проверки. Так вывод упавшего шага
  всегда попадает в отчёт. Статус job это не меняет: он остаётся failed.
  [`scripts/build_report.py`](scripts/build_report.py) собирает markdown со сводной
  таблицей, версиями инструментов и полным выводом каждого шага. Шаги, которые не
  запускались, помечены «⏭ не запускался». Отчёт:
  - публикуется в Job Summary;
  - загружается artifact'ом `static-analysis-report` (`if-no-files-found: error`).
- **Запрещённых конструкций нет:** `|| true`, `continue-on-error` и `set +e` не
  используются.

Работа «стоп-цепочки» проверена на исходном коде: в run 48124520222 black вернул 123,
шаги 2–9 пропущены, отчёт загружен с пометками «⏭ не запускался»
([`reports/ci-before/`](reports/ci-before/static-analysis-report.md)).

## 4. Конфигурация анализаторов и все исключения

Ниже полный список отступлений от настроек по умолчанию.

| Файл | Что делает | Обоснование |
|---|---|---|
| [`.flake8`](.flake8) | `max-line-length = 88` | Задание разрешает `.flake8` с обоснованием. black форматирует под 88 символов, а flake8 по умолчанию требует 79. Без согласования отформатированный black код получает E501: в stage1 их 58. Это единственная настройка, все правила flake8 включены. `extend-ignore = E203` не понадобился: единственный срез с выражением, который black записывает как `s[i + 1 :]`, ушёл при рефакторинге `from_string`. |
| [`pyrefly.toml`](pyrefly.toml) | — | Взят из архива **без изменений** (только перевод строк LF). |
| [`vulture_whitelist.py`](vulture_whitelist.py) | 10 имён публичного API | Разбор в разделе 10. Файл — валидный Python с настоящими импортами: если имя переименуют или удалят, whitelist сразу перестанет соответствовать коду. |
| [`vulture_whitelist_tests.py`](vulture_whitelist_tests.py) | `return_value`, `side_effect`, `server_for_tests` | Ложные срабатывания на mock и фикстуру pytest (раздел 13.1). |
| [`bandit_tests.yaml`](bandit_tests.yaml) | `skips: [B101, B105]` — **только для `tests/`** | `assert` — основной механизм pytest; пароли в тестах — тестовые данные для заглушек (раздел 13.2). `src/` сканируется `bandit -r src` без конфига и без фильтра по уровню. |
| `TestServerClientSystem.py:6` | `# nosec B404` (импорт `subprocess`) | Системный тест обязан запустить JAR сервера, другого способа нет (раздел 13.2). |
| `TestServerClientSystem.py:85` | `# nosec B603` (`subprocess.Popen`) | Фиксированный argv, абсолютный путь к java, без shell и без внешнего ввода (раздел 13.2). |

Флаги командной строки (`--extend-ignore=CCR001`, `--select=CCR001
--max-cognitive-complexity=7`) взяты из задания.

## 5. Блокирующая ошибка: IndentationError

Вывод before (flake8, pyrefly, vulture, black, pytest, bandit):

```text
src/ru/hse/client/AccountManager.py:117:75: E999 IndentationError: unindent does not match any outer indentation level
error: cannot format <project>/src/ru/hse/client/AccountManager.py: cannot use --safe with this file; failed to parse source file AST: unindent does not match any outer indentation level (<unknown>, line 117)
Files skipped (1):
	src/ru/hse/client/AccountManager.py (syntax error while parsing AST from file)
```

Причина: строка `def call_register` начиналась с 0-й колонки, а её тело — с 8-й:

```python
     96
     97	def call_register(self, login: str, password: str) -> OperationResponse:
     98	        assert self.server_auth_data is not None
```

Функция оказывается вне класса и обрывает класс `AccountManager`. Следующий метод
(`call_login`, 4 пробела) не совпадает ни с одним уровнем отступа. Последствия:

- pyrefly выдаёт 6 `parse-error`, 17 `missing-attribute` (у класса «нет»
  `register_exception` и `call_register`) и 4 `bad-return` — 27 из 39 ошибок;
- `import Client` падает, поэтому 4 из 5 тестовых модулей не собираются (pytest, код 2).

**Исправление:** отступ `def call_register` — 4 пробела. Только это изменение отличает
stage1 от before.

## 6. black

**До** (stage1): `13 files would be reformatted, 4 files would be left unchanged`. Diff —
3041 строка: длинные строки, `\`-переносы в `case`, кавычки, пустые строки, отсутствующий
перевод строки в конце 7 файлов. Пример:

```diff
-                    case OperationResponse.CONNECTION_ERROR | \
-                         OperationResponse.UNDEFINED_ERROR | \
-                         OperationResponse.ALREADY_INITIATED:
+                case (
+                    OperationResponse.CONNECTION_ERROR
+                    | OperationResponse.UNDEFINED_ERROR
+                    | OperationResponse.ALREADY_INITIATED
+                ):
```

**Исправление:** `black .` (black 26.12.0, настройки по умолчанию, 88 символов). black
работает в режиме `--safe`: он сравнивает AST до и после форматирования, поэтому смысл
кода не меняется. Новый код (скрипты, whitelist, тесты) тоже отформатирован black.

**После:**

```text
All done! ✨ 🍰 ✨
22 files would be left unchanged.
```

## 7. flake8

**До** (stage1), 84 замечания:

| Код | Кол-во | Что это | Исправление |
|---|---|---|---|
| E501 | 58 | строка длиннее 79 | black + `max-line-length = 88` (раздел 4) |
| F401 | 11 | неиспользуемый импорт: `string`, `atexit`, `threading`, `collections`, `Dict`, `Optional`, `Union`, `javaobj`, `JavaInt`, `closing`, `urlencode` | импорты удалены |
| W292 | 7 | нет перевода строки в конце файла | black |
| F821 | 2 | неопределённое имя `random` (`Account.py:15`) и `timeout` (`ApiClient.py:31`) | **реальные ошибки**, см. ниже |
| F811 | 1 | `from threading import Lock` импортирован дважды | дубликат удалён |
| W293, E303, E305, E225, E203 | 5 | пробелы и пустые строки | black |

**F821 `random`.** `Account.__init__` заполнял `self._private_key` 256 «случайными»
строками через `random.Random(hash(login))`. Модуль `random` не импортирован (вместо него
импортирован неиспользуемый `string`), поэтому **создание любого `Account` падало с
`NameError`**. Именно это даёт 59 из 60 упавших тестов в stage1. `_private_key` нигде не
читается, а «ключ» из `random` с seed от логина не был бы секретом (bandit B311).
Добавлять импорт бессмысленно: мёртвый код удалён вместе с `import string`.

**F821 `timeout`.** В `ApiClient.withdraw` после успешного запроса стоял отладочный блок:

```python
            response.raise_for_status()
            if timeout == -999:
                import time
                time.sleep("5")
            return OperationResponse.from_string(response.text)
        ...
        except Exception as e:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(e))
```

`timeout` не определён. `NameError` перехватывается `except Exception`, поэтому **любой
успешный `withdraw` через HTTP возвращал `UNDEFINED_ERROR`**. Даже при определённом
`timeout` вызов `time.sleep("5")` упал бы с `TypeError` (это видит pyrefly). Блок удалён.
Регрессионный тест: `TestApiClient::test_withdraw_parses_server_answer`.

**После:** пусто, код 0.

## 8. flake8-cognitive-complexity

**До** (порог 7):

```text
src/ru/hse/Account.py:25:5: CCR001 Cognitive complexity is too high (11 > 7)
src/ru/hse/Account.py:49:5: CCR001 Cognitive complexity is too high (8 > 7)
src/ru/hse/Account.py:69:5: CCR001 Cognitive complexity is too high (9 > 7)
src/ru/hse/OperationResponse.py:56:5: CCR001 Cognitive complexity is too high (8 > 7)
```

### 8.1. `Account.withdraw` (11), `deposit` (8), `get_balance` (9)

Три метода — почти одинаковые цепочки `if/elif` из 5–7 веток с вложенными
`if isinstance(response.body, float)`. Они различаются только тем, какие коды ошибок
пропускаются и при каких кодах тело — баланс. В `deposit` была ещё недостижимая строка
`return 42` после `return`.

**Рефакторинг — табличная обработка.** Общий алгоритм вынесен в `_request` (проверки
хранилища и сессии) и `_check_response` (разбор ответа). Различия методов задаются
наборами кодов:

```python
    def withdraw(self, amount: float) -> OperationResponse:
        return self._request(
            lambda storage, session: storage.withdraw(self.login, session, amount),
            self._WITHDRAW_ERRORS,
            self._WITHDRAW_BALANCE_CODES,
        )
    ...
    @staticmethod
    def _check_response(response, error_codes, balance_codes) -> OperationResponse:
        if response.code in error_codes:
            return _ERROR_RESPONSES[response.code]
        if response.code == OperationResponse.UNDEFINED_ERROR:
            return response
        if response.code in balance_codes and isinstance(response.body, float):
            return OperationResponse(response.code, response.body)
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)
```

Наборы повторяют ветки исходных методов **один в один**:

| Метод | Ошибки → типовой ответ | Коды с балансом (float) |
|---|---|---|
| `withdraw` | CONNECTION_ERROR, INCORRECT_SESSION, NOT_LOGGED | SUCCEED, NO_MONEY |
| `deposit` | CONNECTION_ERROR, NOT_LOGGED | SUCCEED |
| `get_balance` | CONNECTION_ERROR, NOT_LOGGED, INCORRECT_SESSION | SUCCEED |

В остальном поведение не изменилось: UNDEFINED_ERROR возвращается как есть, всё прочее
превращается в `INCORRECT_RESPONSE(response)`. Есть одно незначимое отличие:
`get_balance` при INCORRECT_SESSION раньше создавал новый объект
`OperationResponse(INCORRECT_SESSION)`. Теперь он возвращает константу
`INCORRECT_SESSION_RESPONSE` с тем же кодом и пустым телом, как это уже делал `withdraw`.
Все 17 тестов `TestServerlessAccountModuleData` и 26 тестов
`TestServerlessClientIntegrationData` проходят без изменений в проверках.

### 8.2. `OperationResponse.from_string` (8)

Исходный разбор работал на индексах `find("|")` и срезах. В нём была ветка
`elif False: return 42` и `except (ValueError, Exception): pass`. Неудачный разбор
«проваливался» в код ниже, и в `UNDEFINED_ERROR` попадал **обрезанный остаток** строки
вместо исходной: `from_string("0|4|x")` давал тело `'4|x'`.

**Рефакторинг:** разбор разделён на `_parse` (код и режим через `str.partition`) и
`_decode_body` (режимы 1/2/3). Ошибка формата — явный `ValueError`. Публичный
`from_string` ловит только `ValueError` и `RuntimeError` (ошибки десериализации) и
возвращает `UNDEFINED_ERROR` с **исходной** строкой. Широкий `except Exception: pass`
(тот же класс проблемы, что bandit B110) больше не нужен.

### 8.3. Результат

Сложность всех функций после исправлений (`--max-cognitive-complexity=0`), максимум — 5:

```text
OperationResponse._response_to_string 5   AccountManager.register 5   AccountManager.login 5
AccountManager.logout 5                    OperationResponse._parse 4  Account._check_response 4
Client.__init__ 4  ApiClient.ping 4  AccountManager.call_register 4  AccountManager.call_login 4
OperationResponse.to_result_string 3  OperationResponse._decode_body 3  Client._raise_new_exceptions 3
... остальные ≤ 2
```

**После** (порог 7): пусто, код 0.

### 8.4. Ограничение инструмента: `match` не считается

flake8-cognitive-complexity 0.1.0 не знает про оператор `match` (Python 3.10+): ни `match`,
ни `case` не увеличивают сложность. Это проверено на отдельном примере. В
`AccountManager.register`, `login`, `logout`, `call_*` есть `match`, поэтому
инструмент их недооценивает. Их сложность посчитана вручную по методике SonarSource
(`match` — +1 и надбавка за вложенность, как `switch`). Пример для `register`:

| Конструкция | Вклад |
|---|---|
| `if not login or hashed is None` | +1, и +1 за `or` |
| `if active_account` | +1 (`with` вложенность не увеличивает) |
| `if response.code == SUCCEED` | +1 |
| `else` | +1 |
| `match` внутри `else` | +2 |
| **Итого** | **7** |

Так же получается 7 для `login` и `logout` и 6 для `call_register` и `call_login`. Все
значения не превышают порог 7, поэтому эти методы не рефакторились. Причина ограничения
указана, чтобы «зелёный» шаг 3 не создавал ложного впечатления.

## 9. pyrefly

`pyrefly.toml` из архива не изменён. В нём `untyped-def-behavior =
"check-and-infer-return-type"`: тела функций без аннотаций тоже проверяются. Кроме того,
включены как ошибки `bad-index`, `bad-argument-type`, `bad-argument-count`,
`bad-override-param-name`, `bad-return` и `missing-attribute`.

**До:** before — 39 ошибок, из них 27 — следствие IndentationError (раздел 5); stage1 —
18 ошибок. Каждая ошибка stage1 и её исправление:

| # | Место (stage1) | Ошибка pyrefly | Суть | Исправление |
|---|---|---|---|---|
| 1 | `Account.py:15` | `unknown-name` `random` | `NameError` при создании любого `Account` | мёртвый `_private_key` удалён (раздел 7) |
| 2 | `Account.py:17` | `unsupported-operation`: `list[None]` получает `str` | тот же `_private_key = [None] * 256` | удалён вместе с п. 1 |
| 3 | `OperationResponse.py:103` | `not-callable`: `sb()` у `str` | `str(response)` с непустым телом всегда падал с `TypeError` | `return sb` |
| 4 | `OperationResponse.py:114` | `bad-function-definition`: метод без `self` | `helper_function` — мёртвый код с `return 42` и недостижимым `print` | удалён |
| 5 | `AccountManager.py:52` | `bad-argument-type`: `str \| None` вместо `str` (`call_register`) | `get_encoded_password` возвращает `Optional[str]`, проверка `not password` стояла до хеширования и тип не сужала | хеш вычисляется первым, проверка `if not login or hashed is None` сужает тип |
| 6 | `AccountManager.py:65` | `bad-argument-count`: `OperationException(code, response)` | конструктор принимает один `OperationResponse`; ветка падала с `TypeError` вместо регистрации ошибки | `OperationException(OperationResponse(INCORRECT_RESPONSE, response))` |
| 7 | `AccountManager.py:80` | как п. 5 (`call_login`) | — | как п. 5 |
| 8 | `AccountManager.py:94` | как п. 6 (`login`) | — | как п. 6 |
| 9 | `AccountManager.py:142` | `bad-argument-type`: `Unknown \| None` в `logout(active_session: int)` | сессия не сужена до `int` | `session = account.get_active_session(); if session is None: ...` — это заодно исправило сессию 0 (раздел 14) |
| 10–12 | `AccountManager.py:174` | `missing-argument` `resp`, `unexpected-keyword` `code` и `body` | `OperationException(code=..., body=...)` — аргументы для `OperationResponse` переданы исключению; ветка падала с `TypeError` | `OperationException(OperationResponse(code=..., body=...))` |
| 13 | `ApiClient.py:31` | `unknown-name` `timeout` | любой `withdraw` возвращал `UNDEFINED_ERROR` (раздел 7) | отладочный блок удалён |
| 14 | `ApiClient.py:33` | `bad-argument-type`: `time.sleep("5")` | строка вместо числа | удалён вместе с п. 13 |
| 15 | `ApiClient.py:41` | `bad-override-param-name`: `amount` против `balance` | в интерфейсе параметр назывался `balance`, хотя это сумма операции (в JSON — `"amount"`, в `Account.deposit` — `amount`). Вызов по имени `balance=` через интерфейс ломался на реализации | в `IAccountDataSource.withdraw`/`deposit` параметр переименован в `amount`; переименовывался интерфейс, потому что верно название реализации |
| 16–18 | `Client.py:23, 40, 58` | `bad-index`: срез `Collection[...]` | `get_exceptions()` объявлен как `Collection`, у которого нет `__getitem__`, хотя возвращает `list` | `get_exceptions() -> list[OperationException]`; три копии цикла заменены на `_raise_new_exceptions` |

Помимо этих исправлений, аннотированы сигнатуры всех методов `src`. Иначе pyrefly
проверяет вызовы с `Unknown`-типами и пропускает ошибки на границах модулей. Аннотации
выявили ещё два места, которые исправлены без подавлений:

- **Предопределённые ответы `OperationResponse`.** Они были объявлены как `X = None`
  и присваивались после класса. Объявление `None` противоречит фактическому типу.
  Теперь это `X: ClassVar["OperationResponse"]` без значения, а присваивание после
  класса осталось.
- **`Client(auth_source, data_source)`.** При строке-URL **и** непустом `data_source`
  строка уходила в `AccountManager` как источник авторизации и падала позже с
  `AttributeError: 'str' object has no attribute 'register'`. С типом
  `Union[str, IAuthorizationSource, None]` это ошибка типов. Теперь такой вызов сразу
  даёт `TypeError`; тест — `TestApiClient::test_client_rejects_url_with_data_source`.

Для `requests` установлены стабы `types-requests` (`requirements-dev.txt`). Без них
pyrefly считает модуль нетипизированным (`untyped-import`) и не проверяет вызовы
`requests.post(...)`.

**После:**

```text
 INFO Checking project configured at `/home/runner/work/hw6-static-analysis-ci/hw6-static-analysis-ci/pyrefly.toml`
 INFO 0 errors
```

`# type: ignore` не использовался ни разу.

## 10. vulture (src)

**До** (stage1), 34 находки. Каждая отнесена к одной из двух групп.

**Настоящий мёртвый код — удалён:**

| Находка | Решение |
|---|---|
| `Account.py:60` unreachable code after 'return' (100%) | `return 42` после `return` в `deposit` — удалён |
| `OperationResponse.py:70` unsatisfiable 'if' condition (100%) | `elif False: return 42` — удалён |
| `OperationResponse.py:114` unused function `helper_function`, `:117` unreachable code | удалены (также pyrefly п. 4) |
| `ApiClient.py:93` unused method `ping_server` | `subprocess.Popen(f"ping -1 {host}", shell=True)`: B602, инъекция команд, и неработающая команда — у `ping` нет опции `-1` (`ping: invalid option -- '1'`). Удалён |
| `Client.py:16` unused method `get_account_manager` | комментарий «для тестов только», но тесты его не вызывают. Удалён |
| unused import `atexit`, `Dict`, `closing`, `urlencode`, `Union`, `javaobj`, `JavaInt` (90%) | удалены (также flake8 F401) |
| `ApiClient.py:96` unused variable `retry_count` (100%) | параметр игнорировался: `ping` делал одну попытку. Теперь `ping` использует его (одна попытка + `retry_count` повторов), см. раздел 11 |

**Ложные срабатывания — публичный API, внесён в [`vulture_whitelist.py`](vulture_whitelist.py):**

| Находка | Почему не мёртвый код |
|---|---|
| `IAuthorizationSource.py:19` / `ApiClient.py:96` unused method `ping` (60%) | метод интерфейса `IAuthorizationSource` и его HTTP-реализация. Сам клиент его не вызывает, это API для пользователей библиотеки. Теперь покрыт тестами `TestApiClient::test_ping_*` |
| `OperationResponse.py:28–37` unused variable и `:130–139` unused attribute: `ACCOUNT_MANAGER_RESPONSE`, `NO_USER_INCORRECT_PASSWORD_RESPONSE`, `UNDEFINED_ERROR_RESPONSE`, `SUCCEED_RESPONSE`, `NO_MONEY_RESPONSE`, `ENCODING_ERROR_RESPONSE`, `ALREADY_INITIATED_RESPONSE`, `NULL_ARGUMENT_EXCEPTION` (16 строк на 8 имён) | предопределённые ответы — публичные константы, зеркало констант Java-класса `OperationResponse`. Клиент использует только три из них (`CONNECTION_ERROR_RESPONSE`, `NOT_LOGGED_RESPONSE`, `INCORRECT_SESSION_RESPONSE`), но удаление остальных ломает API модуля |

**Находки, которые исчезли без whitelist.** vulture сопоставляет имена, а не области
видимости, поэтому две находки пропали сами:

- `Client.py:7` unused class `Client` (60%) — ложное срабатывание: `Client` — точка входа,
  её используют тесты, а vulture запускается только по `src`. Предупреждение пропало,
  потому что статические методы теперь вызывают `Client._result_or_raise(...)`, и имя
  `Client` встречается в коде.
- `IAuthorizationSource.py:20` unused variable `retry_count` (100%) — параметр
  абстрактного метода с телом `pass`. Пропал, потому что имя `retry_count` используется
  в `ApiClient.ping`.

В before были ещё `Account`, `get_login`, `get_active_session`, `init_data_storage` (60%).
Это следствие IndentationError: vulture не разобрал `AccountManager.py`, где они
используются. В stage1 этих находок нет.

**После:** пусто, код 0.

## 11. bandit (src)

**До** (stage1), 16 находок. Запуск без фильтра по уровню (`bandit -r src`), исправлены
все:

| ID | Уровень | Место | Риск | Исправление |
|---|---|---|---|---|
| B602 ×2 | High | `ApiClient.py:94, 97` | `subprocess.Popen(f"ping -c 1 {host}", shell=True)`: host подставляется в строку shell, `host="x; rm -rf ~"` выполнит команду (CWE-78) | `ping_server` удалён (мёртвый, раздел 10). `ping` переписан на `requests.head(url, timeout=...)` с повторами: проверяется доступность HTTP-сервера (`ApiClient` и так говорит с ним по HTTP), процессы не запускаются |
| B501 | High | `ApiClient.py:53` | `verify=False` в `deposit` отключает проверку TLS-сертификата — при https-адресе возможна атака «человек посередине» (CWE-295) | `verify=False` удалён, проверка сертификата включена (по умолчанию в `requests`) |
| B113 ×6 | Medium | все 6 `requests.post` | без таймаута зависший сервер блокирует клиента навсегда (CWE-400) | шесть копий запроса заменены одним `_post(path, json_body)` с `timeout=REQUEST_TIMEOUT_S` (10 с) |
| B404 | Low | `ApiClient.py:4` | импорт `subprocess` | не нужен после замены `ping` — удалён |
| B403 | Low | `OperationResponse.py:2` | `pickle` — десериализация недоверенных данных (CWE-502) | `pickle` удалён. Это ещё и **функциональная ошибка**: сервер и `from_string` используют Java-сериализацию (`javaobj`), поэтому `to_result_string()` с числом выдавал строку, которую не читал ни сервер, ни сам клиент. Теперь числа сериализуются как `java.lang.Long` и `java.lang.Double` — байт в байт как сервер (проверено на ответах настоящего сервера, `TestOperationResponse`) |
| B311 | Low | `Account.py:15` | `random` для «ключа» | мёртвый `_private_key` удалён (раздел 7) |
| B107 | Low | `AccountManager.py:29` | `get_encoded_password(password: str = "")` — пароль по умолчанию | значение по умолчанию убрано: все вызовы передают пароль явно |
| B101 ×3 | Low | `AccountManager.py:98, 118, 139` | `assert self.server_auth_data is not None`: при `python -O` проверка исчезает | проверка `None` перенесена в конструктор (`OperationException(NULL_ARGUMENT)`), атрибуты стали не-`Optional`, и `assert` больше не нужны. Метод `init` вызывался только из конструктора; повторной инициализации нет ни в `src`, ни в `tests`, поэтому его проверка `ALREADY_INITIATED` была недостижима. Метод встроен в конструктор |

В before находок 12: `AccountManager.py` пропущен из-за синтаксической ошибки, поэтому
B107 и B101 ×3 не видны.

**После:**

```text
Test results:
	No issues identified.

Code scanned:
	Total lines of code: 665
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 0
```

## 12. pytest и новые регрессионные тесты

**До:**

- before: 4 ошибки сбора (`IndentationError`, код 2);
- stage1: `60 failed, 11 passed`:
  - 59 падений — `NameError: name 'random' is not defined`;
  - 1 — `TypeError: 'str' object is not callable`: системный тест регистрации получил
    сессию 0, клиент принял её за ошибку (раздел 14) и упал на `sb()` при печати.

**После:** `113 passed in 6.63s`, в CI вместе с системными тестами на настоящем сервере.
Набор: 71 исходный тест + 42 новых.

Новые тесты фиксируют исправленные дефекты, чтобы они не вернулись:

- **[`TestOperationResponse.py`](tests/ru/hse/client/TestOperationResponse.py)** (26 тестов):
  - разбор настоящих ответов сервера (сессия `java.lang.Long`, баланс
    `java.lang.Double`, захвачены curl);
  - побайтовое совпадение `to_result_string()` с ответом сервера;
  - round-trip для `0`, отрицательных, `2**63-1`, `1e300`, `nan`, строк с `|` и
    вложенных ответов;
  - отказ сериализовать `bool`, `list`, `2**63`;
  - некорректные строки → `UNDEFINED_ERROR` с исходной строкой;
  - `__str__` с телом.
- **[`TestApiClient.py`](tests/ru/hse/client/TestApiClient.py)** (14 тестов, `requests`
  заменён заглушкой):
  - все 6 запросов идут с таймаутом и без `verify=False`;
  - `withdraw` разбирает ответ (регрессия F821 `timeout`);
  - обработка `ConnectionError` и `HTTPError`;
  - `ping`: повторы, отказ, отрицательный `retry_count`;
  - `Client(URL, data_source)` → `TypeError`.
- **[`TestAccountManagerRegressions.py`](tests/ru/hse/client/TestAccountManagerRegressions.py)**
  (2 теста):
  - регистрация и выход с сессией 0;
  - неожиданный код сервера при регистрации → зарегистрированный `INCORRECT_RESPONSE`
    вместо `TypeError`.

Тесты `TestAccountManagerRegressions` проверены на исходном коде, в котором исправлены
только блокирующие ошибки (отступ и `import random`). Оба падают ровно на исправленных
дефектах: `assert None is not None` (сессия 0) и `TypeError:
OperationException.__init__() takes 2 positional arguments but 3 were given`.

**Системный тест** [`TestServerClientSystem.py`](tests/ru/hse/client/TestServerClientSystem.py)
переписан, чтобы стабильно работать в CI:

| Было | Проблема | Стало |
|---|---|---|
| сервер запускается с `cwd=server/` | HSQLDB создаёт `accounts.*` в рабочем каталоге: данные копятся между запусками и засоряют репозиторий | запуск во временном каталоге `tempfile.TemporaryDirectory`: чистая БД на каждый прогон |
| готовность — открытый порт 7000 | сервер вызывает `Javalin.start()` до регистрации маршрутов (гонка): ранний запрос получает 404 | ожидание настоящего ответа API: `get_balance` неизвестной сессии → `NOT_LOGGED`, до 30 с, при неудаче — хвост лога сервера |
| логин `f"login_{randint(0, 2000)}"` | коллизии с уже зарегистрированными логинами (+ B311) | `uuid4().hex[:12]` |
| `"java"` из PATH | B607, частичный путь | абсолютный путь: `JAVA_HOME/bin`, затем `shutil.which` |
| `except Exception: pass` ×2 при остановке | B110: ошибки остановки терялись | `communicate(b"stop\n", timeout=15)`, при таймауте — `kill()` |
| `assert account.active_session` | первая сессия на чистой БД — **0**, и проверка на истинность её отвергала | `assert account.active_session is not None` |
| — | если порт 7000 занят, тест молча шёл к чужому процессу | явная ошибка «порт занят» (проверка с таймаутом 1 с) |

Таймаут в проверке порта нужен из-за WSL: там `connect` к закрытому порту может висеть
больше двух минут, если SYN отбрасывается, а не отклоняется. Без таймаута тест шёл 140 с,
с ним весь набор занимает 7 с.

## 13. Анализ tests/: vulture и bandit

Дополнительные шаги 8 и 9 в CI: `vulture tests vulture_whitelist_tests.py` и
`bandit -c bandit_tests.yaml -r tests`.

### 13.1. vulture

**До:** 117 находок:

| Находка | Кол-во | Вывод |
|---|---|---|
| unused attribute `return_value` | 78 | **ложное срабатывание.** `self.auth_source.login.return_value = ...` настраивает ответ заглушки `create_autospec`: `unittest.mock` читает атрибут при вызове заглушки, а vulture видит только присваивание |
| unused attribute `side_effect` | 5 | **ложное срабатывание**, то же для `side_effect` |
| unused method `server_for_tests` | 1 | **ложное срабатывание.** Это `autouse`-фикстура: pytest вызывает её сам, по имени её никто не вызывает |
| unused variable `encoded_password` | 28 | **настоящий мёртвый код.** `encoded_password = AccountManager.get_encoded_password(...)` нигде не используется (остаток переноса с Java). Присваивания удалены |
| unused variable `encodedIncorrect` | 3 | **настоящий мёртвый код**, удалён |
| unused variable `manager` | 1 | **настоящий мёртвый код** (`manager = None`), удалён |
| unused attribute `activeSession` | 1 | **ошибка в тесте.** `a.activeSession = session_id` — опечатка (Java-имя), у `Account` атрибут `active_session`. Присваивание создавало новый атрибут, и подготовка теста `test_client_logout_not_logged_local` не делала того, что задумано. Исправлено на `a.active_session` |

Ложные срабатывания внесены в [`vulture_whitelist_tests.py`](vulture_whitelist_tests.py):
`NonCallableMock.return_value`, `NonCallableMock.side_effect`, `_.server_for_tests`.

**Перекрёстная проверка: что vulture пропустил.** vulture ищет неиспользуемые *имена* по
всему проекту. Если имя встречается где-нибудь ещё, переменная считается
использованной. Поэтому `tests/` дополнительно проверен pyflakes
(`flake8 --select=F tests` на исходном коде). Он анализирует каждую функцию отдельно и
нашёл мёртвые присваивания, которые vulture пропустил (ложноотрицательные):

| Переменная | Кол-во | Почему vulture молчит |
|---|---|---|
| `start_balance` | 3 | имя используется в других тестах того же модуля |
| `init_balance` | 3 | то же |
| `data_source` | 1 | совпадает с атрибутом `self.data_source` |
| `delta_correct_deposit` | 1 | имя используется в другом тесте |
| `correct_password` | 1 | стал неиспользуемым после удаления `encoded_password` в том же тесте |

Все они удалены. Также удалены неиспользуемые импорты `Account` и `AccountManager` и
исправлена f-строка без подстановок (F541). Присваивания `_ = client.withdraw(...)`
оставлены: это намеренный отказ от результата на шаге «act».

**После:** пусто, код 0.

### 13.2. bandit

**До:** 182 находки, все Low:

| ID | Кол-во | Вывод |
|---|---|---|
| B101 `assert_used` | 142 | **ложное срабатывание для тестов.** pytest проверяет результат через `assert` и переписывает их при импорте. Риск «`python -O` удалит проверки» к тестам не относится: их не запускают с `-O`. Отключено **только для tests** в `bandit_tests.yaml` |
| B105 `hardcoded_password_string` | 33 | **ложное срабатывание.** `"somePassword"` и `"wrongPassword"` — тестовые данные для заглушек и тестового сервера, а не учётные данные какой-либо системы. Отключено только для tests |
| B311 `random` | 2 | **исправлено.** `randint(0, 2000)` для логинов заменён на `uuid4()`: это ещё и устранило коллизии логинов (раздел 12) |
| B110 `try_except_pass` | 2 | **исправлено.** Остановка сервера переписана без проглатывания исключений (раздел 12) |
| B607 `start_process_with_partial_path` | 1 | **исправлено.** `java` ищется по абсолютному пути (`JAVA_HOME/bin`, затем `shutil.which`) |
| B404 `import subprocess` | 1 | **обоснованное исключение** `# nosec B404`: системный тест по заданию работает с настоящим сервером, а сервер — это JAR, который нужно запустить как процесс. Обоснование — комментарий на строке выше |
| B603 `subprocess_without_shell_equals_true` | 1 | **обоснованное исключение** `# nosec B603`: argv фиксирован (`[абсолютный путь к java, "-jar", путь к JAR из репозитория]`), shell не используется, внешнего ввода нет |

`# nosec` указан с конкретным ID проверки, а не общий. Так bandit продолжает проверять эти
строки на остальные правила. Обоснования вынесены в комментарий над строкой: текст после
`# nosec B404` bandit 1.9 пытается разобрать как ID проверок и выдаёт предупреждения.

**После:**

```text
Test results:
	No issues identified.

Code scanned:
	Total lines of code: 1502
	Total lines skipped (#nosec): 0
	Total potential issues skipped due to specifically being disabled (e.g., #nosec BXXX): 2
```

## 14. Найденные дефекты поведения

Анализаторы нашли не только стиль. Ниже ошибки, которые меняли поведение программы.

| Дефект | Кто нашёл | Последствие | Регрессионный тест |
|---|---|---|---|
| `IndentationError` в `AccountManager` | flake8 E999, black, pyrefly | пакет `ru.hse.client` не импортировался | весь набор |
| `NameError: random` в `Account.__init__` | flake8 F821, pyrefly | невозможно создать ни один счёт | 59 тестов stage1 |
| `NameError: timeout` в `ApiClient.withdraw` | flake8 F821, pyrefly | любой успешный `withdraw` по HTTP → `UNDEFINED_ERROR` | `test_withdraw_parses_server_answer` |
| `return sb()` в `__str__` | pyrefly | печать любого ответа с телом → `TypeError` | `test_str_with_body` |
| `pickle` вместо Java-сериализации | bandit B403 | `to_result_string()` с числом нечитаем для сервера и для `from_string` (round-trip давал `UNDEFINED_ERROR`) | `test_to_result_string_matches_server_format`, `test_round_trip*` |
| `OperationException(code, response)` и `OperationException(code=..., body=...)` | pyrefly | при неожиданном коде ответа — `TypeError` вместо зарегистрированной ошибки | `test_register_unexpected_server_code_is_incorrect_response` |
| сессия 0 отвергается | pyrefly п. 9 + системный тест | первая регистрация на чистом сервере (сессия 0): `call_register` проверял `if answer and ...`, `call_logout` — `if not session`. Ответ сервера считался некорректным | `test_register_and_logout_with_session_zero`, системные тесты в CI |
| `ping` через shell без `retry_count` | bandit B602, vulture | инъекция команд, параметр игнорировался | `test_ping_*` |
| `verify=False`, нет таймаутов | bandit B501, B113 | MITM при https, вечное ожидание | `test_requests_use_timeout_and_tls_check` |
| `from_string` возвращал обрезанный остаток | рефакторинг CCR001 | диагностика `UNDEFINED_ERROR` теряла начало ответа | `test_from_string_malformed_is_undefined_error` |
| `Client(URL, data_source)` | pyrefly (после аннотаций) | отложенный `AttributeError` | `test_client_rejects_url_with_data_source` |
| `a.activeSession = ...` в тесте | vulture (tests) | подготовка теста не работала | — (сам тест исправлен) |

Исправление сессии 0 сделано в клиенте, а не в тесте: сервер законно выдаёт 0 как номер
первой сессии. `call_register` и `call_login` теперь проверяют только `isinstance(answer,
int)` — `call_login` и раньше делал именно так. `call_logout` проверяет
`session is None`.

Ветка `case _` с неверным вызовом `OperationException` есть в `register`, `login` и
`logout`. Достижима она только в `register`: `call_register` пропускает
`ALREADY_INITIATED` как есть, и именно этот случай покрыт тестом. В `login` и `logout`
ветка недостижима через `call_login` и `call_logout`: они уже сводят все прочие коды к
`INCORRECT_RESPONSE`. Это защитный код, его вызовы исправлены по ошибкам pyrefly.

## 15. Что сознательно не исправлялось

Эти проблемы известны. Они выходят за рамки задания или находятся на стороне сервера:

- **Кодировка русских сообщений.** Сервер не указывает charset, поэтому `requests`
  декодирует текст как ISO-8859-1 и русские сообщения превращаются в кракозябры. Сервер
  менять нельзя, а угадывать кодировку на клиенте — менять протокол.
- **`Account.deposit` не выделяет `INCORRECT_SESSION`.** В исходном коде эта ветка была
  только у `withdraw` и `get_balance`, и рефакторинг сохранил поведение. Ответ
  `INCORRECT_SESSION` на пополнение превращается в `INCORRECT_RESPONSE`. Исправление
  изменило бы контракт, который проверяют существующие тесты.
- **Сообщения печатаются в stdout** через `print`, а не в stderr или `logging`. Это
  исходное поведение `Client`, его проверяют тесты.
- **Ошибки сервера** (`HomeTask04Java.jar`), найденные в ДЗ 3, — вне объекта анализа.

## 16. Как воспроизвести

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
scripts/check_all.sh          # та же цепочка, что в CI; отчёт — reports/static-analysis-report.md
scripts/check_all.sh --keep-going   # не останавливаться на первой ошибке
```

Для системных тестов нужна Java 17+ в `PATH` или `JAVA_HOME`. Можно указать уже
запущенный сервер: `SERVER_URL=http://host:7000 pytest`.
