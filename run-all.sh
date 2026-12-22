#!/usr/bin/env bash
# Usage: ./run-all.sh [profile ...]
# Runs a smoke check, then each profile against the local copy, saves each HTML report
# in reports/<profile>, and builds the combined report. Default: every profile (about 1 h 50 min).
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"
PROFILES=("$@")
[[ ${#PROFILES[@]} -eq 0 ]] && PROFILES=(baseline load150 load300 stress throughput endurance)

echo "== smoke check =="
if ! ./run-test.sh smoke local; then
  echo "Smoke check failed. Fix it before running the load tests."
  exit 1
fi
python3 scripts/check_results.py "$(cat results/LAST_RUN)/report" > /dev/null || {
  echo "Smoke check found problems:"; python3 scripts/check_results.py "$(cat results/LAST_RUN)/report"; exit 1; }

for p in "${PROFILES[@]}"; do
  echo "== $p =="
  if ./run-test.sh "$p" local; then
    rm -rf "reports/$p"
    cp -r "$(cat results/LAST_RUN)/report" "reports/$p"
    echo "Saved reports/$p"
  else
    echo "$p did not complete; its report was not saved."
  fi
done

./build-report.sh