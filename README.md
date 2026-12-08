# HW6: статический анализ и CI

[![static-analysis](https://github.com/Roman-Andr/hw6-static-analysis-ci/actions/workflows/static-analysis.yml/badge.svg)](https://github.com/Roman-Andr/hw6-static-analysis-ci/actions/workflows/static-analysis.yml)

Клиент банковского сервиса из `Task 6.zip` (пакет `ru.hse`). Код проверен цепочкой
статических анализаторов, найденные ошибки исправлены, проверки автоматизированы в
GitHub Actions.

- **Аналитическая часть отчёта** (разбор ошибок, вывод до и после, обоснование изменений):
  [`REPORT.md`](REPORT.md).
- **Фактическая часть отчёта:** artifact `static-analysis-report` каждого прогона
  workflow, а также Job Summary прогона. Копии лежат в [`reports/`](reports).

## Цепочка проверок

[`.github/workflows/static-analysis.yml`](.github/workflows/static-analysis.yml)
запускается на `push` и `pull_request` и выполняет шаги строго по порядку. После первой
ошибки остальные шаги не запускаются.

| # | Команда |
|---|---|
| 1 | `black --check --diff .` |
| 2 | `flake8 --extend-ignore=CCR001 src` |
| 3 | `flake8 --select=CCR001 --max-cognitive-complexity=7 src` |
| 4 | `pyrefly check` (`pyrefly.toml` из архива без изменений) |
| 5 | `vulture src vulture_whitelist.py` |
| 6 | `bandit -r src` |
| 7 | `pytest -v` (включая системные тесты с настоящим сервером, нужна Java 17+) |
| 8 | `vulture tests vulture_whitelist_tests.py` (дополнительный анализ `tests/`) |
| 9 | `bandit -c bandit_tests.yaml -r tests` (дополнительный анализ `tests/`) |

Вывод каждого шага сохраняет [`scripts/run_check.sh`](scripts/run_check.sh). Markdown-отчёт
собирает [`scripts/build_report.py`](scripts/build_report.py) — даже если какой-то шаг
упал.

## Локальный запуск

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
scripts/check_all.sh                 # та же цепочка, отчёт — reports/static-analysis-report.md
scripts/check_all.sh --keep-going    # выполнить все шаги даже после ошибки
```

Системным тестам нужна Java 17+ в `PATH` или `JAVA_HOME`: они запускают
`server/HomeTask04Java.jar` во временном каталоге. Можно указать уже запущенный сервер:
`SERVER_URL=http://localhost:7000 pytest`.

## Структура

| Путь | Что это |
|---|---|
| `src/ru/hse/` | исправленный код клиента |
| `tests/ru/hse/client/` | исходные тесты (исправлены) и новые регрессионные: `TestOperationResponse.py`, `TestApiClient.py`, `TestAccountManagerRegressions.py` |
| `server/` | сервер из архива (JAR и зависимости) |
| `.flake8`, `pyrefly.toml`, `vulture_whitelist.py`, `vulture_whitelist_tests.py`, `bandit_tests.yaml` | настройки анализаторов; каждое отступление от умолчаний обосновано в `REPORT.md`, раздел 4 |
| `requirements.txt` / `requirements-dev.txt` | зависимости проекта / закреплённые версии анализаторов |
| `scripts/` | обёртка шага, локальная цепочка, генератор отчёта |
| `reports/before/`, `reports/stage1/` | вывод всех проверок на исходном коде и после исправления блокирующего отступа |
| `reports/ci/`, `reports/ci-before/` | artifact'ы GitHub Actions: зелёный прогон и прогон на исходном коде |
| `GitHubURL.txt` | адрес репозитория |
