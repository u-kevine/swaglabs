#!/usr/bin/env bash
# Usage: ./run-test.sh <smoke|baseline|load150|load300|stress|endurance|throughput> [local|live] [extra JMeter -J settings]
set -euo pipefail

PROFILE="${1:-smoke}"
TARGET="${2:-local}"
shift $(( $# < 2 ? $# : 2 ))
EXTRA=("$@")

case "$PROFILE" in
  smoke)      LOAD="-Jlight.users=1 -Jlight.rampup=1 -Jlight.duration=60 -Jmedium.users=0 -Jpeak.users=0 -Jstress.users=0 -Jendurance.users=0 -Jthroughput.users=0" ;;
  baseline)   LOAD="-Jlight.users=50 -Jmedium.users=0 -Jpeak.users=0 -Jstress.users=0 -Jendurance.users=0 -Jthroughput.users=0" ;;
  load150)    LOAD="-Jlight.users=0 -Jmedium.users=150 -Jpeak.users=0 -Jstress.users=0 -Jendurance.users=0 -Jthroughput.users=0" ;;
  load300)    LOAD="-Jlight.users=0 -Jmedium.users=0 -Jpeak.users=300 -Jstress.users=0 -Jendurance.users=0 -Jthroughput.users=0" ;;
  stress)     LOAD="-Jlight.users=0 -Jmedium.users=0 -Jpeak.users=0 -Jstress.users=500 -Jendurance.users=0 -Jthroughput.users=0" ;;
  endurance)  LOAD="-Jlight.users=0 -Jmedium.users=0 -Jpeak.users=0 -Jstress.users=0 -Jendurance.users=150 -Jthroughput.users=0" ;;
  throughput) LOAD="-Jlight.users=0 -Jmedium.users=0 -Jpeak.users=0 -Jstress.users=0 -Jendurance.users=0 -Jthroughput.users=100 -Jthink.on=false -Jthink.min=0 -Jthink.range=0" ;;
  *) echo "Unknown profile '$PROFILE'. Use: smoke, baseline, load150, load300, stress, endurance, throughput"; exit 1 ;;
esac

case "$TARGET" in
  local) SITE="-Jprotocol=http -Jhost=127.0.0.1 -Jport=3000"; URL="http://127.0.0.1:3000/" ;;
  live)  SITE="-Jprotocol=https -Jhost=www.saucedemo.com -Jport=443"; URL="https://www.saucedemo.com/" ;;
  *) echo "Unknown target '$TARGET'. Use: local or live"; exit 1 ;;
esac

if [[ "$TARGET" == "live" && "$PROFILE" != "smoke" && "${CI:-}" != "true" ]]; then
  echo "WARNING: '$PROFILE' sends real load to www.saucedemo.com, a shared public demo."
  read -r -p "Continue against the live site? [y/N] " ans
  [[ "$ans" =~ ^[Yy]$ ]] || exit 1
fi

if ! curl -sf -o /dev/null "$URL"; then
  echo "$URL is not reachable. For 'local', start Swag Labs first (see README)."
  exit 1
fi

if [[ -n "${JMETER_HOME:-}" ]]; then JMETER="$JMETER_HOME/bin/jmeter"; else JMETER="jmeter"; fi

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT="$HERE/results/${PROFILE}_${TARGET}_$(date +%Y%m%d-%H%M%S)"
mkdir -p "$OUT"

echo "Running '$PROFILE' against '$TARGET'. Results: $OUT"
# shellcheck disable=SC2086
"$JMETER" -n \
  -t "$HERE/jmeter/SwagLabs_Performance.jmx" \
  -q "$HERE/jmeter/swaglabs.properties" \
  $LOAD $SITE "${EXTRA[@]}" \
  "-Jjmeter.reportgenerator.report_title=Swag Labs - $PROFILE ($TARGET)" \
  -l "$OUT/results.jtl" \
  -j "$OUT/jmeter.log" \
  -e -o "$OUT/report"

echo "$OUT" > "$HERE/results/LAST_RUN"
echo "Done. Report: $OUT/report/index.html"