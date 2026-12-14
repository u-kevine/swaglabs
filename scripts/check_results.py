"""Checks a JMeter HTML Dashboard against the goals: 95th percentile < 2 s, errors <= 1 %."""
import argparse
import json
import pathlib
import sys

P95_LIMIT_MS = 2000
ERROR_LIMIT_PCT = 1.0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("report_dir")
    ap.add_argument("--summary")
    a = ap.parse_args()

    stats_file = pathlib.Path(a.report_dir) / "statistics.json"
    if not stats_file.exists():
        print(f"No statistics.json in {a.report_dir}")
        return 1
    stats = json.loads(stats_file.read_text(encoding="utf-8"))

    rows, failures = [], []
    for label, s in sorted(stats.items(), key=lambda kv: (kv[0] == "Total", kv[0])):
        p95 = s["pct2ResTime"]
        err = s["errorPct"]
        ok_time = label == "Total" or p95 < P95_LIMIT_MS
        ok_err = label != "Total" or err <= ERROR_LIMIT_PCT
        if not ok_time:
            failures.append(f"{label}: 95th percentile {p95:.0f} ms (goal < {P95_LIMIT_MS} ms)")
        if not ok_err:
            failures.append(f"Overall error rate {err:.2f} % (goal <= {ERROR_LIMIT_PCT} %)")
        rows.append((label, s["sampleCount"], s["meanResTime"], s["pct1ResTime"], p95,
                     s["throughput"], err, "PASS" if ok_time and ok_err else "FAIL"))

    lines = ["| Step | Samples | Avg (ms) | 90th (ms) | 95th (ms) | Throughput (req/s) | Errors (%) | Goal |",
             "|---|---:|---:|---:|---:|---:|---:|---|"]
    for r in rows:
        lines.append(f"| {r[0]} | {r[1]} | {r[2]:.0f} | {r[3]:.0f} | {r[4]:.0f} | {r[5]:.2f} | {r[6]:.2f} | {r[7]} |")
    verdict = "All goals met." if not failures else "Goals missed:\n" + "\n".join(f"- {f}" for f in failures)
    table = "\n".join(lines)

    print(table)
    print()
    print(verdict)
    if a.summary:
        with open(a.summary, "a", encoding="utf-8") as fh:
            fh.write("## Performance results\n\n" + table + "\n\n" + verdict + "\n")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
