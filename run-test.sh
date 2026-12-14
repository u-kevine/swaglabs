#!/usr/bin/env bash
# Usage: ./run-test.sh <smoke|baseline|load150|load300|stress|endurance> [live|local]
set -euo pipefail

PROFILE="${1:-smoke}"
TARGET="${2:-live}"

case "$PROFILE" in
  smoke)     LOAD="-Jlight.users=1 -Jlight.rampup=1 -Jlight.duration=60 -Jmedium.users=0 -Jpeak.users=0 -Jstress.users=0 -Jendurance.users=0" ;;
  baseline)  LOAD="-Jlight.users=50 -Jmedium.users=0 -Jpeak.users=0 -Jstress.users=0 -Jendurance.users=0" ;;
  load150)   LOAD="-Jlight.users=0 -Jmedium.users=150 -Jpeak.users=0 -Jstress.users=0 -Jendurance.users=0" ;;
  load300)   LOAD="-Jlight.users=0 -Jmedium.users=0 -Jpeak.users=300 -Jstress.users=0 -Jendurance.users=0" ;;
  stress)    LOAD="-Jlight.users=0 -Jmedium.users=0 -Jpeak.users=0 -Jstress.users=500 -Jendurance.users=0" ;;
  endurance) LOAD="-Jlight.users=0 -Jmedium.users=0 -Jpeak.users=0 -Jstress.users=0 -Jendurance.users=150" ;;
  *) echo "Unknown profile '$PROFILE'. Use: smoke, baseline, load150, load300, stress, endurance"; exit 1 ;;
esac

case "$TARGET" in
  live)  SITE="-Jprotocol=https -Jhost=www.saucedemo.com -Jport=443" ;;
  local) SITE="-Jprotocol=http -Jhost=127.0.0.1 -Jport=3000" ;;
  *) echo "Unknown target '$TARGET'. Use: live or local"; exit 1 ;;
esac

if [[ "$TARGET" == "live" && "$PROFILE" =~ ^(load300|stress|endurance)$ && "${CI:-}" != "true" ]]; then
  echo "WARNING: '$PROFILE' puts heavy load on www.saucedemo.com, a shared public site."
  read -r -p "Continue against the live site? [y/N] " ans
  [[ "$ans" =~ ^[Yy]$ ]] || exit 1
fi

if [[ -n "${JMETER_HOME:-}" ]]; then JMETER="$JMETER_HOME/bin/jmeter"; else JMETER="jmeter"; fi

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TS="$(date +%Y%m%d-%H%M%S)"
OUT="$HERE/results/${PROFILE}_${TARGET}_${TS}"
mkdir -p "$OUT"

echo "Running '$PROFILE' against '$TARGET'. Results: $OUT"
# shellcheck disable=SC2086
"$JMETER" -n \
  -t "$HERE/jmeter/SwagLabs_Performance.jmx" \
  -q "$HERE/jmeter/swaglabs.properties" \
  $LOAD $SITE \
  "-Jjmeter.reportgenerator.report_title=Swag Labs - $PROFILE ($TARGET)" \
  -l "$OUT/results.jtl" \
  -j "$OUT/jmeter.log" \
  -e -o "$OUT/report"

echo "$OUT" > "$HERE/results/LAST_RUN"
echo "Done. Report: $OUT/report/index.html"
