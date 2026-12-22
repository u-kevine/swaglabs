# Swag Labs Performance Testing with JMeter

Performance tests for [Swag Labs](https://www.saucedemo.com/) with Apache JMeter 5.6.3: load, stress, endurance and throughput runs, an HTML Dashboard per run, one combined report page, and a GitHub Actions pipeline.


## Folder contents

```
jmeter/SwagLabs_Performance.jmx   JMeter test plan
jmeter/swaglabs.properties        report settings
run-test.sh / run-test.bat        run one test
run-all.sh                        run every test, then build the report
build-report.sh                   build the combined report from saved runs
scripts/check_results.py          check one run against the requirements
scripts/compare_runs.py           check scalability across load levels
scripts/build_index.py            build reports/index.html
scripts/perfcommon.py             shared requirement settings
reports/                          saved HTML Dashboards and the combined report
docs/                             test plan, final report, All_Results.md
.github/workflows/                GitHub Actions pipeline
```

## 1. Set up 

```
nvm install 24
cd ~
git clone https://github.com/saucelabs/sample-app-web.git
cd sample-app-web
npm ci
npm run build

curl -sSfL -o /tmp/jmeter.tgz https://archive.apache.org/dist/jmeter/binaries/apache-jmeter-5.6.3.tgz
tar -xzf /tmp/jmeter.tgz -C ~
echo 'export JMETER_HOME=~/apache-jmeter-5.6.3' >> ~/.bashrc
export JMETER_HOME=~/apache-jmeter-5.6.3
```

Java 17 or newer is needed (`java -version`). Set **GitHub Settings → Codespaces → Default idle timeout** to 120 minutes so the Codespace does not sleep during long runs.

## 2. Start Swag Labs (terminal 1)

```
cd ~/sample-app-web
npx vite preview --port 3000 --host 127.0.0.1
```

Wait for `Local: http://127.0.0.1:3000/` and leave this terminal running. Ctrl+C stops the server.

## 3. Run one test (terminal 2)

```
cd /workspaces/swaglabs
./run-test.sh smoke
```

| Profile | Users | Duration | Think time |
|---|---|---|---|
| `smoke` | 1 | 1 min | 1–3 s |
| `baseline` | 50 | 5 min | 1–3 s |
| `load150` | 150 | 10 min | 1–3 s |
| `load300` | 300 | 10 min | 1–3 s |
| `stress` | climbs to 500 over 10 min, holds 5 min | 15 min | 1–3 s |
| `endurance` | 150 | 60 min | 1–3 s |
| `throughput` | 100 | 5 min | none, capped at 500 requests/s |

Each run creates `results/<profile>_local_<date-time>/` with `results.jtl`, `jmeter.log` and `report/index.html` (the HTML Dashboard).

Check the run and save its report:

```
python3 scripts/check_results.py "$(cat results/LAST_RUN)/report"
cp -r "$(cat results/LAST_RUN)/report" reports/<profile>
```

Add `--throughput-run` to the check for the throughput run.

Extra JMeter settings can follow the target, for example a 1-minute throughput run:

```
./run-test.sh throughput local -Jthroughput.duration=60 -Jthroughput.rampup=10
```

`live` targets www.saucedemo.com; every live run except `smoke` asks for confirmation, because it is a shared public demo.

## 4. Run everything at once

```
./run-all.sh
```

Runs a smoke check first, then `baseline`, `load150`, `load300`, `stress`, `throughput` and `endurance` (about 1 hour 50 minutes), saves each report in `reports/<profile>` and builds the combined report. To run only some profiles:

```
./run-all.sh baseline stress throughput
```

## 5. Build and open the report with everything

```
./build-report.sh
python3 -m http.server 8080 --directory reports
```

Open port 8080 (the pop-up, or the globe icon in the **Ports** tab). Ctrl+C stops the server.

`build-report.sh` creates:

- **`reports/index.html`**: one page in the JMeter dashboard style. At the top, the four requirements with PASS / FAIL across all runs. Below, a collapsible section per run with its requirements, critical transactions and all requests, and a button that opens the run's full JMeter dashboard with charts.
- **`docs/All_Results.md`**: every run's tables and the scalability comparison in one text file, ready to paste into the final report.

Run it again after every new test. To keep a copy on your laptop, right-click `reports` in the Explorer → **Download…** and open `index.html`.

## 6. Check scalability on its own

```
python3 scripts/compare_runs.py 50=reports/baseline 150=reports/load150 300=reports/load300 500=reports/stress
```

Scalability passes when, as users increase:

- each critical transaction's 95th percentile at most doubles from one level to the next (growth below 100 ms is ignored as noise) and stays under 2 s up to 300 users,
- requests per second per user stay within 80% of the lowest load level, so throughput grows with users,
- errors stay at or below 1% up to 300 users.

## 7. Save results to GitHub

```
git add reports docs
git commit -m "Add test reports and combined report"
git push
```

## 8. CI/CD with GitHub Actions

- A push that changes `jmeter/`, `run-test.sh` or the workflow runs a smoke check against a local copy built in the pipeline.
- **Actions → Performance Tests → Run workflow** runs any profile. Only `smoke` may use the live site.
- Each run's summary page shows the requirement results. **Artifacts** holds the HTML Dashboard and the combined report page (`ci-report/index.html`).
- The run fails (red) if a checked requirement is not met.

GitHub's runners are a separate machine from your Codespace, so the `throughput` run there gives a second measurement of the 500 requests/s requirement.


