"""Builds the markdown report (factual part) from the saved console output.

Every check of the chain is started through ``scripts/run_check.sh``, which
stores the command, the console output and the exit code in ``reports/raw``.
This script puts them together in chain order. A step without saved output
did not run because an earlier step failed.

Usage: python scripts/build_report.py [--raw-dir DIR] [--out FILE] [--title TEXT]
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

# Chain order. The commands themselves live in .github/workflows/static-analysis.yml
# (and scripts/check_all.sh); run_check.sh saves the exact command it ran.
STEPS = [
    ("1-black", "1. black — форматирование"),
    ("2-flake8", "2. flake8 — стиль и базовые ошибки (src)"),
    ("3-cognitive", "3. flake8-cognitive-complexity — когнитивная сложность (src)"),
    ("4-pyrefly", "4. pyrefly — проверка типов"),
    ("5-vulture", "5. vulture — мёртвый код (src)"),
    ("6-bandit", "6. bandit — уязвимости (src)"),
    ("7-pytest", "7. pytest — тесты"),
    ("8-vulture-tests", "8. vulture — мёртвый код (tests, дополнительно)"),
    ("9-bandit-tests", "9. bandit — уязвимости (tests, дополнительно)"),
]

TOOLS = [
    ("python", [sys.executable, "--version"]),
    ("black", ["black", "--version"]),
    ("flake8", ["flake8", "--version"]),
    ("pyrefly", ["pyrefly", "--version"]),
    ("vulture", ["vulture", "--version"]),
    ("bandit", ["bandit", "--version"]),
    ("pytest", ["pytest", "--version"]),
    ("java", ["java", "-version"]),
]


def read(path: Path) -> str | None:
    if not path.exists():
        return None
    return path.read_text(encoding="utf-8", errors="replace")


def fence(text: str) -> str:
    """Code block whose fence is longer than any backtick run inside."""
    longest = run = 0
    for char in text:
        run = run + 1 if char == "`" else 0
        longest = max(longest, run)
    ticks = "`" * max(3, longest + 1)
    body = text if text.endswith("\n") or not text else text + "\n"
    return f"{ticks}text\n{body}{ticks}\n"


def tool_version(command: list[str]) -> str:
    if shutil.which(command[0]) is None and command[0] != sys.executable:
        return "не установлен"
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=60, check=False
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return f"ошибка: {error}"
    output = (result.stdout or result.stderr).strip()
    return output.splitlines()[0] if output else "?"


def metadata() -> list[str]:
    env = os.environ
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    lines = [f"- Время формирования: {now}"]
    if env.get("GITHUB_ACTIONS") == "true":
        server = env.get("GITHUB_SERVER_URL", "https://github.com")
        repo = env.get("GITHUB_REPOSITORY", "")
        run_id = env.get("GITHUB_RUN_ID", "")
        attempt = env.get("GITHUB_RUN_ATTEMPT", "1")
        lines += [
            f"- Репозиторий: [{repo}]({server}/{repo})",
            f"- Событие: `{env.get('GITHUB_EVENT_NAME', '')}`, "
            f"ветка/ref: `{env.get('GITHUB_REF_NAME', '')}`",
            f"- Коммит: [`{env.get('GITHUB_SHA', '')[:12]}`]"
            f"({server}/{repo}/commit/{env.get('GITHUB_SHA', '')})",
            f"- Запуск: [{env.get('GITHUB_WORKFLOW', '')} #{env.get('GITHUB_RUN_NUMBER', '')}"
            f" (attempt {attempt})]({server}/{repo}/actions/runs/{run_id})",
            f"- Runner: {env.get('RUNNER_OS', '')} {env.get('RUNNER_ARCH', '')}",
        ]
    else:
        try:
            sha = subprocess.run(
                ["git", "rev-parse", "--short=12", "HEAD"],
                capture_output=True,
                text=True,
                check=False,
            ).stdout.strip()
        except OSError:
            sha = ""
        lines += [
            "- Запуск: локальный (`scripts/check_all.sh`)",
            f"- Коммит: `{sha or '?'}`",
            f"- Платформа: {platform.platform()}",
        ]
    return lines


def build(raw_dir: Path, title: str) -> tuple[str, bool]:
    rows = []
    sections = []
    all_ok = True
    for step_id, default_title in STEPS:
        step_title = (read(raw_dir / f"{step_id}.title") or default_title).strip()
        command = (read(raw_dir / f"{step_id}.cmd") or "").strip()
        exit_text = read(raw_dir / f"{step_id}.exit")
        log = read(raw_dir / f"{step_id}.log")

        if exit_text is None:
            all_ok = False
            status = "⏭ не запускался"
            exit_cell = "—"
        else:
            code = int(exit_text.strip())
            exit_cell = str(code)
            status = "✅ пройдено" if code == 0 else "❌ ошибка"
            all_ok = all_ok and code == 0

        anchor = step_id
        rows.append(
            f"| [{step_title}](#{anchor}) | `{command or '—'}` | {exit_cell} | {status} |"
        )

        section = [f'<a id="{anchor}"></a>', "", f"## {step_title}", ""]
        if exit_text is None:
            section.append(
                "Шаг не выполнялся: цепочка остановилась на предыдущей ошибке."
            )
        else:
            section += [
                f"Команда: `{command}`",
                "",
                f"Код возврата: **{exit_cell}** — {status}",
                "",
                "Консольный вывод:",
                "",
                fence(log if log else "(пустой вывод)\n"),
            ]
        sections.append("\n".join(section))

    verdict = (
        "✅ Все шаги завершились с кодом 0."
        if all_ok
        else "❌ Есть шаги с ошибкой или не выполненные шаги."
    )
    versions = "\n".join(
        f"| {name} | `{tool_version(command)}` |" for name, command in TOOLS
    )
    parts = [
        f"# {title}",
        "",
        *metadata(),
        "",
        f"**Итог:** {verdict}",
        "",
        "## Сводка",
        "",
        "| Шаг | Команда | Код | Результат |",
        "|---|---|---|---|",
        *rows,
        "",
        "## Версии инструментов",
        "",
        "| Инструмент | Версия |",
        "|---|---|",
        versions,
        "",
        *sections,
    ]
    return "\n".join(parts).rstrip() + "\n", all_ok


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", default="reports/raw", type=Path)
    parser.add_argument("--out", default="reports/static-analysis-report.md", type=Path)
    parser.add_argument(
        "--title", default="Отчёт статического анализа (фактическая часть)"
    )
    args = parser.parse_args()

    report, _ = build(args.raw_dir, args.title)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(report, encoding="utf-8")
    print(f"report written to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
