import sys

from perfcommon import CRITICAL, fmt, load_stats, scalability, summarise


def main() -> int:
    levels = []
    for arg in sys.argv[1:]:
        users, path = arg.split("=", 1)
        stats = load_stats(path)
        if stats is None:
            sys.exit(f"No statistics.json in {path}")
        levels.append((int(users), summarise(stats)))
    if len(levels) < 2:
        sys.exit(__doc__)
    levels.sort(key=lambda x: x[0])

    head = "| Critical transaction | " + " | ".join(f"{u} users 95th (ms)" for u, _ in levels) + " |"
    lines = [head, "|---|" + "---:|" * len(levels)]
    for i, (name, _) in enumerate(CRITICAL):
        vals = [s["critical"][i][2]["pct2ResTime"] if s["critical"][i][2] else None for _, s in levels]
        lines.append(f"| {name} | " + " | ".join(fmt(v) for v in vals) + " |")
    lines += ["", "| Users | Requests/s | Requests/s per user | Error rate (%) |", "|---:|---:|---:|---:|"]
    for u, s in levels:
        lines.append(f"| {u} | {s['rps']:.1f} | {s['rps'] / u:.2f} | {s['err_pct']:.2f} |")

    problems = scalability(levels)
    print("\n".join(lines))
    print()
    print("Scalability: PASS" if not problems else "Scalability: FAIL\n- " + "\n- ".join(problems))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())