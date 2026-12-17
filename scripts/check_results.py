"""Checks one JMeter HTML Dashboard against the performance goals."""
import argparse
import json
import pathlib
import sys

P95_LIMIT_MS = 2000
ERROR_LIMIT_PCT = 1.0
THROUGHPUT_GOAL = 500.0


def load(report_dir):
    f = pathlib.Path(report_dir) / "statistics.json"
    if not f.exists():
        sys.exit(f"No statistics.json in {report_dir}")
    return json.loads(f.read_text(encoding="utf-8"))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("report_dir")
    ap.add_argument("--throughput-run", action="store_true",
                    help="this run is the throughput test, so check the 500 requests/s goal")
    ap.add_argument("--summary", help="markdown file to append the result to")
    a = ap.parse_args()
    stats = load(a.report_dir)

    tx = {k: v for k, v in stats.items() if k.startswith("T0")}
    req = {k: v for k, v in stats.items() if k.startswith("R0")}
    req_count = sum(v["sampleCount"] for v in req.values())
    req_errors = sum(v["errorCount"] for v in req.values())
    error_pct = 100.0 * req_errors / req_count if req_count else 100.0
    req_per_s = sum(v["throughput"] for v in req.values())
    worst_label, worst = max(((k, v["pct2ResTime"]) for k, v in tx.items()), key=lambda kv: kv[1], default=("-", 0))

    goals = [
        ("Response time: 95th percentile of every step", f"< {P95_LIMIT_MS} ms",
         f"{worst:.0f} ms (slowest: {worst_label})", "PASS" if tx and worst < P95_LIMIT_MS else "FAIL"),
        ("Error rate (all requests)", f"<= {ERROR_LIMIT_PCT} %", f"{error_pct:.2f} %",
         "PASS" if req_count and error_pct <= ERROR_LIMIT_PCT else "FAIL"),
        ("Throughput (all requests)", f">= {THROUGHPUT_GOAL:.0f} req/s", f"{req_per_s:.1f} req/s",
         ("PASS" if req_per_s >= THROUGHPUT_GOAL else "FAIL") if a.throughput_run else "NOT CHECKED (use the throughput run)"),
        ("Scalability (50 -> 150 -> 300 users)", "gradual growth", "-",
         "NOT CHECKED (use scripts/compare_runs.py)"),
    ]

    lines = ["| Step | Samples | Avg (ms) | 90th (ms) | 95th (ms) | Throughput (/s) | Errors (%) |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for k in sorted(tx) + sorted(req):
        s = stats[k]
        lines.append(f"| {k} | {s['sampleCount']} | {s['meanResTime']:.0f} | {s['pct1ResTime']:.0f} | "
                     f"{s['pct2ResTime']:.0f} | {s['throughput']:.2f} | {s['errorPct']:.2f} |")
    lines += ["", "| Goal | Target | Result | Status |", "|---|---|---|---|"]
    lines += [f"| {g} | {t} | {r} | {st} |" for g, t, r, st in goals]

    failed = [g for g, _, _, st in goals if st == "FAIL"]
    verdict = ("Goals missed: " + "; ".join(failed)) if failed else "Every goal checked in this run passed."
    text = "\n".join(lines) + "\n\n" + verdict + "\n"
    print(text)
    if a.summary:
        with open(a.summary, "a", encoding="utf-8") as fh:
            fh.write("## Performance results\n\n" + text)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())