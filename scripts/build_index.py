import html
import pathlib
import sys
from datetime import datetime

from perfcommon import (ERROR_LIMIT_PCT, P95_LIMIT_MS, REQUIREMENTS, RUNS, SCALING_RUNS, THROUGHPUT_GOAL,
                        fmt, load_stats, run_requirements, scalability, summarise)


def label(status):
    cls = {"PASS": "ok", "FAIL": "bad"}.get(status.split(" ")[0], "na")
    return f'<span class="label {cls}">{html.escape(status)}</span>'


def overall(found):
    by_key = {k: s for k, _, _, _, s in found}
    rows = []

    timed = [(t, s) for k, t, _, _, s in found if s["worst"] is not None]
    if timed:
        t, s = max(timed, key=lambda x: x[1]["worst"])
        ok = all(s2["worst"] < P95_LIMIT_MS and not s2["missing"] for _, s2 in timed)
        rows.append((REQUIREMENTS["response"], f"95th percentile < {P95_LIMIT_MS} ms in every run",
                     f"slowest: {s['worst_name']} {fmt(s['worst'])} ms ({t})", "PASS" if ok else "FAIL"))
    else:
        rows.append((REQUIREMENTS["response"], f"95th percentile < {P95_LIMIT_MS} ms", "no runs", "NOT RUN"))

    if "throughput" in by_key:
        s = by_key["throughput"]
        rows.append((REQUIREMENTS["throughput"], f">= {THROUGHPUT_GOAL:.0f} requests/s (throughput run)",
                     f"{s['rps']:.1f} requests/s", "PASS" if s["rps"] >= THROUGHPUT_GOAL else "FAIL"))
    else:
        rows.append((REQUIREMENTS["throughput"], f">= {THROUGHPUT_GOAL:.0f} requests/s", "throughput run not found", "NOT RUN"))

    max_key = next((k for k in ["stress", "load300", "load150", "baseline"] if k in by_key), None)
    if max_key:
        s = by_key[max_key]
        rows.append((REQUIREMENTS["errors"], f"<= {ERROR_LIMIT_PCT:g}% at the highest load run",
                     f"{s['err_pct']:.2f}% in {max_key} ({s['errors']:,} of {s['requests']:,})",
                     "PASS" if s["err_pct"] <= ERROR_LIMIT_PCT else "FAIL"))
    else:
        rows.append((REQUIREMENTS["errors"], f"<= {ERROR_LIMIT_PCT:g}%", "no load runs", "NOT RUN"))

    users = {k: u for k, _, u, _ in RUNS}
    levels = [(users[k], by_key[k]) for k in SCALING_RUNS if k in by_key]
    if len(levels) >= 2:
        problems = scalability(levels)
        result = ", ".join(f"{u} users: {s['rps']:.0f} req/s" for u, s in levels)
        if problems:
            result += " | " + "; ".join(problems)
        rows.append((REQUIREMENTS["scalability"], "gradual growth across " + " / ".join(str(u) for u, _ in levels) + " users",
                     result, "FAIL" if problems else "PASS"))
    else:
        rows.append((REQUIREMENTS["scalability"], "gradual growth across load levels", "needs 2 or more load runs", "NOT RUN"))
    return rows


def req_table(rows):
    body = "".join(f"<tr><td>{html.escape(r)}</td><td>{html.escape(t)}</td><td>{html.escape(res)}</td><td>{label(st)}</td></tr>"
                   for r, t, res, st in rows)
    return f'<table class="ts goals"><thead><tr><th>Requirement</th><th>Target</th><th>Result</th><th>Status</th></tr></thead><tbody>{body}</tbody></table>'


def critical_table(s):
    rows = []
    for name, lab, r in s["critical"]:
        if r:
            rows.append(f"<tr><td>{html.escape(name)}</td><td>{html.escape(lab)}</td><td>{fmt(r['sampleCount'])}</td>"
                        f"<td>{fmt(r['meanResTime'])}</td><td>{fmt(r['pct1ResTime'])}</td><td>{fmt(r['pct2ResTime'])}</td>"
                        f"<td>{fmt(r['maxResTime'])}</td><td>{fmt(r['errorPct'], 2)}</td></tr>")
        else:
            rows.append(f"<tr><td>{html.escape(name)}</td><td>missing</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td><td>-</td></tr>")
    return ('<table class="ts"><thead><tr><th>Transaction</th><th>JMeter step</th><th>Samples</th><th>Avg (ms)</th>'
            '<th>90th (ms)</th><th>95th (ms)</th><th>Max (ms)</th><th>Errors (%)</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table>')


def request_table(stats, s):
    rows = []
    for k in sorted(x for x in stats if x.startswith("R0")):
        r = stats[k]
        rows.append(f"<tr><td>{k}</td><td>{fmt(r['sampleCount'])}</td><td>{fmt(r['meanResTime'])}</td>"
                    f"<td>{fmt(r['pct2ResTime'])}</td><td>{fmt(r['maxResTime'])}</td><td>{fmt(r['throughput'], 2)}</td>"
                    f"<td>{fmt(r['errorPct'], 2)}</td></tr>")
    rows.append(f"<tr class='total'><td>All requests</td><td>{s['requests']:,}</td><td></td><td></td><td></td>"
                f"<td>{s['rps']:.1f}</td><td>{s['err_pct']:.2f}</td></tr>")
    return ('<table class="ts"><thead><tr><th>Request</th><th>Samples</th><th>Avg (ms)</th><th>95th (ms)</th>'
            '<th>Max (ms)</th><th>Throughput (/s)</th><th>Errors (%)</th></tr></thead><tbody>' + "".join(rows) + '</tbody></table>')


def section(key, title, desc, stats, s):
    reqs = run_requirements(s, key == "throughput")
    passed = not any(st == "FAIL" for *_, st in reqs)
    return f'''
<details class="panel" id="{key}">
  <summary>
    <span class="caret"></span>
    <span class="name">{title}</span>
    <span class="desc">{desc}</span>
    <span class="nums">{s["requests"]:,} requests · {s["err_pct"]:.2f}% errors · slowest 95th {fmt(s["worst"])} ms · {s["rps"]:.1f} req/s</span>
    {label("PASS" if passed else "FAIL")}
  </summary>
  <div class="panel-body">
    <h4>Requirements checked in this run</h4>
    {req_table(reqs)}
    <h4>Critical transactions</h4>
    {critical_table(s)}
    <h4>All requests</h4>
    {request_table(stats, s)}
    <a class="btn" href="{key}/index.html" target="_blank">Open full JMeter dashboard (charts)</a>
  </div>
</details>'''


def main():
    root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "reports")
    found = []
    for key, title, users, desc in RUNS:
        stats = load_stats(root / key)
        if stats:
            found.append((key, title, users, desc, summarise(stats)))
            found[-1] = found[-1] + (stats,)
    if not found:
        sys.exit(f"No reports with statistics.json found in {root}/")
    found5 = [(k, t, u, d, s) for k, t, u, d, s, _ in found]

    overall_rows = overall(found5)
    total_req = sum(s["requests"] for *_, s, _ in found)
    total_err = sum(s["errors"] for *_, s, _ in found)
    sections = "".join(section(k, t, d, st, s) for k, t, _, d, s, st in found)

    def run_passed(k, s):
        return not any(x[3] == "FAIL" for x in run_requirements(s, k == "throughput"))

    nav = "".join(f'<li><a href="#{k}">{t} {label("PASS" if run_passed(k, s) else "FAIL")}</a></li>'
                  for k, t, _, _, s, _ in found)
    page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Swag Labs Performance Dashboard</title>
<style>
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: "Helvetica Neue", Helvetica, Arial, sans-serif; font-size: 14px; line-height: 1.43; color: #333; background: #fff; }}
a {{ color: #337ab7; text-decoration: none; }} a:hover {{ text-decoration: underline; }}
.navbar {{ background: #f8f8f8; border-bottom: 1px solid #e7e7e7; height: 51px; display: flex; align-items: center; padding: 0 15px; }}
.navbar .brand {{ font-size: 18px; color: #777; }}
.sidebar {{ position: fixed; top: 51px; left: 0; bottom: 0; width: 250px; background: #f8f8f8; border-right: 1px solid #e7e7e7; overflow-y: auto; }}
.sidebar ul {{ list-style: none; margin: 0; padding: 0; }}
.sidebar li a {{ display: flex; justify-content: space-between; align-items: center; padding: 10px 15px; border-bottom: 1px solid #e7e7e7; color: #337ab7; }}
.sidebar li a:hover {{ background: #eee; text-decoration: none; }}
.sidebar .head {{ padding: 10px 15px; border-bottom: 1px solid #e7e7e7; color: #555; font-weight: bold; }}
.page {{ margin-left: 250px; padding: 20px 30px 40px; border-left: 1px solid #e7e7e7; min-height: calc(100vh - 51px); }}
.panel {{ border: 1px solid #ddd; border-radius: 4px; margin-bottom: 20px; background: #fff; box-shadow: 0 1px 1px rgba(0,0,0,.05); }}
.panel-heading {{ background: #f5f5f5; border-bottom: 1px solid #ddd; padding: 10px 15px; border-radius: 3px 3px 0 0; text-align: center; font-size: 16px; color: #333; }}
.panel-body {{ padding: 15px; }}
.info td {{ border: 1px solid #ddd; padding: 5px 8px; }}
.info td:first-child {{ width: 40%; }}
table {{ border-collapse: collapse; width: 100%; }}
.ts {{ font-size: 12px; border: 1px solid #cdcdcd; margin-bottom: 14px; }}
.ts th {{ background: #99bfe6; color: #000; border: 1px solid #cdcdcd; padding: 4px; font-weight: bold; }}
.ts td {{ border: 1px solid #cdcdcd; padding: 4px; text-align: right; }}
.ts td:first-child, .ts th:first-child {{ text-align: left; }}
.ts tbody tr:nth-child(odd) td {{ background: #ebf2fa; }}
.ts tbody tr:hover td {{ background: #d9d9d9; }}
.ts tr.total td {{ font-weight: bold; }}
.goals td {{ text-align: left; }}
.label {{ display: inline-block; padding: .2em .6em .3em; font-size: 75%; font-weight: bold; line-height: 1; color: #fff; border-radius: .25em; white-space: nowrap; }}
.label.ok {{ background: #5cb85c; }} .label.bad {{ background: #d9534f; }} .label.na {{ background: #777; }}
details.panel > summary {{ list-style: none; cursor: pointer; background: #f5f5f5; padding: 10px 15px; display: flex; align-items: center; gap: 12px; border-radius: 3px; }}
details.panel[open] > summary {{ border-bottom: 1px solid #ddd; border-radius: 3px 3px 0 0; }}
details.panel > summary::-webkit-details-marker {{ display: none; }}
details.panel > summary:hover {{ background: #ececec; }}
.caret {{ width: 0; height: 0; border-top: 5px solid transparent; border-bottom: 5px solid transparent; border-left: 6px solid #777; transition: transform .15s; }}
details[open] .caret {{ transform: rotate(90deg); }}
.name {{ font-size: 16px; font-weight: bold; min-width: 160px; }}
.desc {{ color: #777; flex: 1; }}
.nums {{ color: #555; font-size: 12px; }}
h4 {{ font-size: 14px; margin: 6px 0 8px; }}
.btn {{ display: inline-block; margin-top: 4px; padding: 6px 12px; font-size: 14px; color: #fff; background: #337ab7; border: 1px solid #2e6da4; border-radius: 4px; }}
.btn:hover {{ background: #286090; text-decoration: none; }}
.footer {{ font-size: 12px; color: #777; }}
@media (max-width: 800px) {{ .sidebar {{ display: none; }} .page {{ margin-left: 0; }} }}
</style></head>
<body>
<div class="navbar"><span class="brand">Swag Labs Performance Dashboard</span></div>
<div class="sidebar"><div class="head">Test runs</div><ul>{nav}</ul></div>
<div class="page">
  <div class="panel">
    <div class="panel-heading">Requirements</div>
    <div class="panel-body">{req_table(overall_rows)}</div>
  </div>
  <div class="panel">
    <div class="panel-heading">Test and Report information</div>
    <div class="panel-body"><table class="info">
      <tr><td>Tool</td><td>Apache JMeter 5.6.3</td></tr>
      <tr><td>Target</td><td>local copy of Swag Labs (http://127.0.0.1:3000)</td></tr>
      <tr><td>Test runs</td><td>{len(found)}: {", ".join(t for _, t, *_ in found)}</td></tr>
      <tr><td>Requests sent</td><td>{total_req:,}</td></tr>
      <tr><td>Failed requests</td><td>{total_err:,}</td></tr>
      <tr><td>Generated</td><td>{datetime.now():%d %b %Y, %H:%M}</td></tr>
    </table></div>
  </div>
  {sections}
  <p class="footer">Critical transactions: open home page, login and product search (product list), checkout.
  Sorting the product list, product details and add to cart run inside the browser and send no request to the server,
  so there is nothing to time for them; their code is delivered and checked in "Open home page".
  Each run's full JMeter dashboard opens in a new tab.</p>
</div>
<script>
document.querySelectorAll('.sidebar a').forEach(function (a) {{
  a.addEventListener('click', function () {{
    var d = document.querySelector(a.getAttribute('href'));
    if (d) d.open = true;
  }});
}});
</script>
</body></html>
'''
    out = root / "index.html"
    out.write_text(page, encoding="utf-8")
    print(f"Wrote {out} with {len(found)} runs: {', '.join(t for _, t, *_ in found)}")


if __name__ == "__main__":
    main()