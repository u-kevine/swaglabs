"""Checks scalability across load levels.

Usage: python scripts/compare_runs.py 50=<report dir> 150=<report dir> 300=<report dir> [500=<report dir>]

Scalability passes when, from one load level to the next, every step's 95th percentile
at most doubles, and every level up to 300 users stays under 2000 ms with errors <= 1 %.
"""
import json
import pathlib
import sys

P95_LIMIT_MS = 2000
ERROR_LIMIT_PCT = 1.0
MAX_GROWTH = 2.0


def num(value):
    try:
        f = float(value)
    except (TypeError, ValueError):
        return None
    return None if f != f else f


def main() -> int:
    runs = []
    for arg in sys.argv[1:]:
        users, path = arg.split("=", 1)
        raw = json.loads((pathlib.Path(path) / "statistics.json").read_text(encoding="utf-8"))
        stats = {k: {f: num(v) for f, v in s.items() if f != "transaction"} for k, s in raw.items()}
        runs.append((int(users), stats))
    if len(runs) < 2:
        sys.exit(__doc__)
    runs.sort(key=lambda r: r[0])

    steps = sorted({k for _, s in runs for k in s if k.startswith("T0")})
    problems = []
    lines = ["| Step | " + " | ".join(f"{u} users 95th (ms)" for u, _ in runs) + " |",
             "|---|" + "---:|" * len(runs)]
    for step in steps:
        vals = [s.get(step, {}).get("pct2ResTime") for _, s in runs]
        lines.append(f"| {step} | " + " | ".join("-" if v is None else f"{v:.0f}" for v in vals) + " |")
        for (u1, _), (u2, _), v1, v2 in zip(runs, runs[1:], vals, vals[1:]):
            if v1 and v2 and v2 > MAX_GROWTH * v1:
                problems.append(f"{step}: 95th grew {v2 / v1:.1f}x from {u1} to {u2} users")
        for (u, _), v in zip(runs, vals):
            if u <= 300 and v is not None and v >= P95_LIMIT_MS:
                problems.append(f"{step}: 95th is {v:.0f} ms at {u} users")

    lines += ["", "| Users | Error rate (%) | Requests/s |", "|---:|---:|---:|"]
    for u, s in runs:
        req = [v for k, v in s.items() if k.startswith("R0")]
        n = sum(v["sampleCount"] or 0 for v in req)
        err = 100.0 * sum(v["errorCount"] or 0 for v in req) / n if n else 100.0
        lines.append(f"| {u} | {err:.2f} | {sum(v['throughput'] or 0 for v in req):.1f} |")
        if u <= 300 and err > ERROR_LIMIT_PCT:
            problems.append(f"error rate {err:.2f} % at {u} users")

    print("\n".join(lines))
    print()
    print("Scalability: PASS" if not problems else "Scalability: FAIL\n- " + "\n- ".join(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
