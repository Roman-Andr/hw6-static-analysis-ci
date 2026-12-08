#!/usr/bin/env bash
# Runs one check of the chain, shows its console output and saves it for the
# markdown report. The exit code of the check is returned unchanged, so a
# failing analyzer fails the CI step.
#
# Usage: scripts/run_check.sh <id> <title> <command> [args...]
set -uo pipefail

if [ "$#" -lt 3 ]; then
    echo "usage: $0 <id> <title> <command> [args...]" >&2
    exit 2
fi

id="$1"
title="$2"
shift 2

out_dir="${REPORT_RAW_DIR:-reports/raw}"
mkdir -p "$out_dir"
printf '%s\n' "$title" > "$out_dir/$id.title"
printf '%s\n' "$*" > "$out_dir/$id.cmd"

"$@" 2>&1 | tee "$out_dir/$id.log"
code="${PIPESTATUS[0]}"

printf '%s\n' "$code" > "$out_dir/$id.exit"
exit "$code"
