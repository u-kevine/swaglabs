import argparse
import sys

from perfcommon import fmt, load_stats, run_requirements, summarise


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("report_dir")
    ap.add_argument("--throughput-run", action="store_true",
                    help="this is the throughput run, so check the 500 requests/s requirement")
    ap.add_argument("--summary", help="markdown file to append the result to")
    a = ap.parse_args()

    stats = load_stats(a.report_dir)
    if stats is None:
        sys.exit(f"No statistics.json in {a.report_dir}")
    s = summarise(stats)

    lines = ["**Critical transactions**", "",
             "| Transaction | JMeter step | Samples | Avg (ms) | 90th (ms) | 95th (ms) | Max (ms) | Errors (%) |",
             "|---|---|---:|---:|---:|---:|---:|---:|"]
    for name, label, row in s["critical"]:
        if row:
            lines.append(f"| {name} | {label} | {fmt(row['sampleCount'])} | {fmt(row['meanResTime'])} | "
                         f"{fmt(row['pct1ResTime'])} | {fmt(row['pct2ResTime'])} | {fmt(row['maxResTime'])} | "
                         f"{fmt(row['errorPct'], 2)} |")
        else:
            lines.append(f"| {name} | missing | - | - | - | - | - | - |")

    lines += ["", "**All requests**", "",
              "| Request | Samples | Avg (ms) | 95th (ms) | Max (ms) | Throughput (/s) | Errors (%) |",
              "|---|---:|---:|---:|---:|---:|---:|"]
    for k in sorted(x for x in stats if x.startswith("R0")):
        r = stats[k]
        lines.append(f"| {k} | {fmt(r['sampleCount'])} | {fmt(r['meanResTime'])} | {fmt(r['pct2ResTime'])} | "
                     f"{fmt(r['maxResTime'])} | {fmt(r['throughput'], 2)} | {fmt(r['errorPct'], 2)} |")
    lines.append(f"| **All requests** | {s['requests']:,} | | | | {s['rps']:.1f} | {s['err_pct']:.2f} |")

    reqs = run_requirements(s, a.throughput_run)
    lines += ["", "**Requirements**", "", "| Requirement | Target | Result | Status |", "|---|---|---|---|"]
    lines += [f"| {r} | {t} | {res} | {st} |" for r, t, res, st in reqs]

    failed = [r for r, _, _, st in reqs if st == "FAIL"]
    verdict = ("Requirements not met: " + "; ".join(failed)) if failed else "Every requirement checked in this run passed."
    text = "\n".join(lines) + "\n\n" + verdict + "\n"
    print(text)
    if a.summary:
        with open(a.summary, "a", encoding="utf-8") as fh:
            fh.write("## Performance results\n\n" + text)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())