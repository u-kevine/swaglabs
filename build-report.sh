#!/usr/bin/env bash
# Usage: ./build-report.sh
# Builds the combined report from the runs saved in reports/:
#   reports/index.html     one page with the requirements and a section per run
#   docs/All_Results.md    every run's tables plus the scalability comparison
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE"
OUT=docs/All_Results.md

python3 scripts/build_index.py reports || exit 1

echo "# Swag Labs: all test results" > "$OUT"
echo "" >> "$OUT"
echo "Generated $(date '+%d %b %Y %H:%M'). Requirements: 95th percentile under 2 s for critical transactions, 500 requests/s, at most 1% errors under maximum load, scalability under increasing load." >> "$OUT"
for p in smoke baseline load150 load300 stress endurance throughput; do
  [[ -f "reports/$p/statistics.json" ]] || continue
  flag=""; [[ "$p" == "throughput" ]] && flag="--throughput-run"
  printf "\n## %s\n\n" "$p" >> "$OUT"
  python3 scripts/check_results.py "reports/$p" $flag >> "$OUT"
done

LEVELS=()
[[ -f reports/baseline/statistics.json ]] && LEVELS+=("50=reports/baseline")
[[ -f reports/load150/statistics.json ]] && LEVELS+=("150=reports/load150")
[[ -f reports/load300/statistics.json ]] && LEVELS+=("300=reports/load300")
[[ -f reports/stress/statistics.json ]] && LEVELS+=("500=reports/stress")
if [[ ${#LEVELS[@]} -ge 2 ]]; then
  printf "\n## Scalability\n\n" >> "$OUT"
  python3 scripts/compare_runs.py "${LEVELS[@]}" >> "$OUT"
fi

echo "Wrote $OUT"
echo "Open the report: python3 -m http.server 8080 --directory reports  (then open port 8080)"