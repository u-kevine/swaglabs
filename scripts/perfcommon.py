"""Shared goals and helpers for the result scripts."""
import json
import pathlib

P95_LIMIT_MS = 2000
ERROR_LIMIT_PCT = 1.0
THROUGHPUT_GOAL = 500.0
MAX_GROWTH = 2.0
GROWTH_FLOOR_MS = 100
MIN_RATE_SHARE = 0.8

REQUIREMENTS = {
    "response": "Response time: under 2 seconds for all critical transactions",
    "throughput": "Throughput: handle 500 requests per second",
    "errors": "Error rate: no more than 1% of requests fail under maximum load",
    "scalability": "Scalability: performance under increasing loads",
}

CRITICAL = [
    ("Open home page (login page)", ["T01_Open_Home_Page", "T01_Open_Login_Page"]),
    ("Login and product search (product list)", ["T02_Login", "T02_Login_View_Products"]),
    ("Checkout", ["T06_Checkout_Complete", "T03_Checkout_Complete"]),
]

REQUESTS = ["R01_Login_Page_HTML", "R02_App_Script", "R03_Styles", "R04_Product_Image",
            "R05_Checkout_Complete_Image"]

RUNS = [
    ("smoke", "Smoke", 1, "1 user, 1 min: checks the script works"),
    ("baseline", "Baseline", 50, "50 users, 5 min: normal load"),
    ("load150", "Load (150 users)", 150, "150 users, 10 min: busy day"),
    ("load300", "Load (300 users)", 300, "300 users, 10 min: peak day"),
    ("stress", "Stress", 500, "climbs to 500 users: maximum load"),
    ("endurance", "Endurance", 150, "150 users, 60 min: sustained load"),
    ("throughput", "Throughput", 100, "100 users, no pauses: 500 requests/s target"),
]
SCALING_RUNS = ["baseline", "load150", "load300", "stress"]


def num(value):
    try:
        f = float(value)
    except (TypeError, ValueError):
        return None
    return None if f != f else f


def fmt(value, digits=0):
    return "-" if value is None else f"{value:,.{digits}f}"


def load_stats(report_dir):
    f = pathlib.Path(report_dir) / "statistics.json"
    if not f.exists():
        return None
    raw = json.loads(f.read_text(encoding="utf-8"))
    return {label: {k: (v if k == "transaction" else num(v)) for k, v in s.items()} for label, s in raw.items()}


def summarise(stats):
    critical = []
    for name, labels in CRITICAL:
        label = next((l for l in labels if (stats.get(l, {}).get("sampleCount") or 0) > 0), None)
        critical.append((name, label, stats.get(label) if label else None))
    req = {k: v for k, v in stats.items() if k.startswith("R0")}
    n = int(sum(v["sampleCount"] or 0 for v in req.values()))
    errors = int(sum(v["errorCount"] or 0 for v in req.values()))
    timed = [(name, row["pct2ResTime"]) for name, _, row in critical if row and row["pct2ResTime"] is not None]
    worst_name, worst = max(timed, key=lambda kv: kv[1], default=("-", None))
    missing = [name for name, _, row in critical if row is None]
    missing += [r for r in REQUESTS if not (stats.get(r, {}).get("sampleCount") or 0)]
    return {
        "critical": critical,
        "requests": n,
        "errors": errors,
        "err_pct": 100.0 * errors / n if n else 100.0,
        "rps": sum(v["throughput"] or 0 for v in req.values()),
        "worst": worst,
        "worst_name": worst_name,
        "missing": missing,
    }


def run_requirements(s, throughput_run=False):
    rows = []
    if s["missing"]:
        rows.append(("Every step of the journey ran", "all critical transactions and requests have samples",
                     "missing: " + ", ".join(s["missing"]), "FAIL"))
    ok = not s["missing"] and s["worst"] is not None and s["worst"] < P95_LIMIT_MS
    rows.append((REQUIREMENTS["response"], f"95th percentile < {P95_LIMIT_MS} ms",
                 f"slowest: {s['worst_name']} {fmt(s['worst'])} ms", "PASS" if ok else "FAIL"))
    if throughput_run:
        rows.append((REQUIREMENTS["throughput"], f">= {THROUGHPUT_GOAL:.0f} requests/s",
                     f"{s['rps']:.1f} requests/s", "PASS" if s["rps"] >= THROUGHPUT_GOAL else "FAIL"))
    else:
        rows.append((REQUIREMENTS["throughput"], f">= {THROUGHPUT_GOAL:.0f} requests/s",
                     f"{s['rps']:.1f} requests/s", "NOT CHECKED (throughput run only)"))
    rows.append((REQUIREMENTS["errors"], f"<= {ERROR_LIMIT_PCT:g}% of requests",
                 f"{s['err_pct']:.2f}% ({s['errors']:,} of {s['requests']:,})",
                 "PASS" if s["requests"] and s["err_pct"] <= ERROR_LIMIT_PCT else "FAIL"))
    rows.append((REQUIREMENTS["scalability"], "gradual growth across load levels", "-",
                 "NOT CHECKED (compare_runs.py)"))
    return rows


def scalability(levels):
    """levels: list of (users, summary) sorted by users. Returns (table_rows, problems)."""
    problems = []
    base_share = None
    for (u, s) in levels:
        share = s["rps"] / u if u else 0
        if base_share is None:
            base_share = share
        elif base_share and share < MIN_RATE_SHARE * base_share:
            problems.append(f"{u} users: {share:.2f} requests/s per user, below 80% of {base_share:.2f} at the lowest load")
        if u <= 300 and s["err_pct"] > ERROR_LIMIT_PCT:
            problems.append(f"{u} users: error rate {s['err_pct']:.2f}%")
    for i, (name, _) in enumerate(CRITICAL):
        vals = [(u, s["critical"][i][2]["pct2ResTime"] if s["critical"][i][2] else None) for u, s in levels]
        for (u1, v1), (u2, v2) in zip(vals, vals[1:]):
            if v1 and v2 and v2 >= GROWTH_FLOOR_MS and v2 > MAX_GROWTH * v1:
                problems.append(f"{name}: 95th grew {v2 / v1:.1f}x from {u1} to {u2} users")
        for u, v in vals:
            if u <= 300 and v is not None and v >= P95_LIMIT_MS:
                problems.append(f"{name}: 95th {v:.0f} ms at {u} users")
    return problems