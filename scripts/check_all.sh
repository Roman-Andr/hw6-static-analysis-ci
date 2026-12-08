#!/usr/bin/env bash
# Local copy of the CI chain (.github/workflows/static-analysis.yml): runs the
# same commands in the same order and builds the same markdown report.
#
# Usage: scripts/check_all.sh [--keep-going]
#   --keep-going  run every step even after a failure (used for the "before" snapshot)
# Expects the analyzers on PATH, e.g. `source .venv/bin/activate` first.
set -uo pipefail
cd "$(dirname "$0")/.."

keep_going=0
[ "${1:-}" = "--keep-going" ] && keep_going=1

raw="${REPORT_RAW_DIR:-reports/raw}"
rm -rf "$raw"
export REPORT_RAW_DIR="$raw"

# Optional configs are passed only if they exist, so the same script can
# take the "before" snapshot of the original project (which has none of them).
vulture_src_wl=(); [ -f vulture_whitelist.py ] && vulture_src_wl=(vulture_whitelist.py)
vulture_tests_wl=(); [ -f vulture_whitelist_tests.py ] && vulture_tests_wl=(vulture_whitelist_tests.py)
bandit_tests_cfg=(); [ -f bandit_tests.yaml ] && bandit_tests_cfg=(-c bandit_tests.yaml)

failed=0
step() {
    if [ "$failed" -ne 0 ] && [ "$keep_going" -eq 0 ]; then
        return
    fi
    scripts/run_check.sh "$@" || failed=1
}

step 1-black "1. black — форматирование" black --check --diff .
step 2-flake8 "2. flake8 — стиль и базовые ошибки (src)" flake8 --extend-ignore=CCR001 src
step 3-cognitive "3. flake8-cognitive-complexity — когнитивная сложность (src)" flake8 --select=CCR001 --max-cognitive-complexity=7 src
step 4-pyrefly "4. pyrefly — проверка типов" pyrefly check
step 5-vulture "5. vulture — мёртвый код (src)" vulture src "${vulture_src_wl[@]}"
step 6-bandit "6. bandit — уязвимости (src)" bandit -r src
step 7-pytest "7. pytest — тесты" pytest -v
step 8-vulture-tests "8. vulture — мёртвый код (tests, дополнительно)" vulture tests "${vulture_tests_wl[@]}"
step 9-bandit-tests "9. bandit — уязвимости (tests, дополнительно)" bandit "${bandit_tests_cfg[@]}" -r tests

python scripts/build_report.py --raw-dir "$raw" --out "${REPORT_OUT:-reports/static-analysis-report.md}" ${REPORT_TITLE:+--title "$REPORT_TITLE"}
exit "$failed"
