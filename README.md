# Swag Labs Performance Testing with JMeter

Load, stress, endurance and throughput tests for [Swag Labs](https://www.saucedemo.com/) with Apache JMeter 5.6.3, HTML Dashboard reports and a GitHub Actions pipeline.

## Folder contents

```
jmeter/SwagLabs_Performance.jmx         JMeter test plan
jmeter/swaglabs.properties              Report settings
run-test.bat / run-test.sh              Run one test and build its HTML report
scripts/check_results.py                Checks one report against the goals
scripts/compare_runs.py                 Checks scalability across 50 / 150 / 300 users
.github/workflows/performance-tests.yml GitHub Actions pipeline
docs/Final_Performance_Report_Template.md
reports/                                HTML reports for submission
```

## 1. Set up (Windows)

1. Install **Java 17**, **Node.js 24** and **Git**.
2. Download the **JMeter 5.6.3** binaries .zip from https://jmeter.apache.org/download_jmeter.cgi and unzip it to `C:\tools\apache-jmeter-5.6.3`.
3. Run `setx JMETER_HOME "C:\tools\apache-jmeter-5.6.3"`, then open a new terminal.

## 2. Start a local copy of Swag Labs

The tests target a local copy by default, so they don't load the shared public demo. In a separate folder:

```
git clone https://github.com/saucelabs/sample-app-web.git
npm ci
npm run build
npx vite preview --port 3000 --host 127.0.0.1
```

Leave this window open while testing.

## 3. Run the tests

From the project folder:

```
run-test.bat smoke
run-test.bat baseline
run-test.bat load150
run-test.bat load300
run-test.bat stress
run-test.bat endurance
run-test.bat throughput
```

Each run creates `results\<profile>_local_<date-time>\` containing `results.jtl`, `jmeter.log` and `report\index.html`, the **HTML Dashboard**.

Add `live` to target www.saucedemo.com (for example `run-test.bat smoke live`). Every live run except `smoke` asks for confirmation.

## 4. Check the results

```
python scripts\check_results.py results\baseline_local_<date-time>\report
python scripts\check_results.py results\throughput_local_<date-time>\report --throughput-run
python scripts\compare_runs.py 50=results\baseline_...\report 150=results\load150_...\report 300=results\load300_...\report
```

`check_results.py` checks the response-time and error goals, and the throughput goal with `--throughput-run`. It lists any goal it didn't check. `compare_runs.py` checks scalability: from one load level to the next, every step's 95th percentile must at most double, and stay under 2 s up to 300 users.

## 5. Save the reports 

Copy each run's `report` folder into `reports\` (`reports\baseline\`, `reports\load150\`, `reports\load300\`, `reports\stress\`, `reports\endurance\`, `reports\throughput\`), then commit and push them.

## 6. CI/CD with GitHub Actions

- A push that changes `jmeter/` or `run-test.sh` runs the smoke check against a local copy that the pipeline builds itself.
- **Actions → Performance Tests → Run workflow** runs any profile. Only `smoke` may use the live site.
- Each run's summary page shows the results table and goal status. The HTML Dashboard is under **Artifacts**.