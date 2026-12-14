# Swag Labs Performance Testing with JMeter

Performance, load, stress and endurance tests for [Swag Labs](https://www.saucedemo.com/) using Apache JMeter 5.6.3, with HTML Dashboard reports and a GitHub Actions pipeline.

## What's in this folder

```
swaglabs-perf/
├── jmeter/
│   ├── SwagLabs_Performance.jmx   The JMeter test plan
│   ├── users.csv                  Test users (username, password)
│   └── swaglabs.properties        Report settings (percentiles, APDEX, no sub-results)
├── run-test.bat                   Run a test on Windows
├── run-test.sh                    Run a test on macOS / Linux / Git Bash (used by CI)
├── scripts/check_results.py       Checks a report against the goals (used by CI)
├── .github/workflows/performance-tests.yml   GitHub Actions pipeline
├── docs/Final_Performance_Report_Template.md Fill this in after your runs
└── reports/                       Copy each run's HTML report here to submit it
```

## 1. Set up (Windows)

1. Install **Java 17** (for example Eclipse Temurin 17). Check it in a new Command Prompt: `java -version`
2. Download **JMeter 5.6.3** (the "Binaries" .zip) from https://jmeter.apache.org/download_jmeter.cgi and unzip it, for example to `C:\tools\apache-jmeter-5.6.3`.
3. Tell the scripts where JMeter is (one time):
   `setx JMETER_HOME "C:\tools\apache-jmeter-5.6.3"`
   Then close and reopen the Command Prompt.
4. Put this `swaglabs-perf` folder wherever you keep your projects, for example `C:\projects\swaglabs-perf`.

## 2. Look at the test in the JMeter GUI

Run `%JMETER_HOME%\bin\jmeter.bat`, then **File > Open** `jmeter\SwagLabs_Performance.jmx`.

- **Config - Target Site and Think Time:** the website address and the pause between steps.
- **HTTP Request Defaults / Header / Cookie / Cache Managers:** make JMeter behave like a browser.
- **Test Users (users.csv):** each virtual user takes a username from the file.
- **TG-01 … TG-05:** one thread group per load level. Each contains the same journey:
  `01_Open_Login_Page` → `02_Login_Browse_Products` → `03_View_Product_Details` → `04_Add_To_Cart_View_Cart` → `TX_Checkout_Process` (`05`, `06`, `07`).
- Every step has a **1–3 s random think time** and two **assertions** (status 200, page title "Swag Labs").
- **Summary Report** and **Aggregate Report** listeners show results while running in the GUI.

Only TG-01 has users by default (50), so pressing Start in the GUI never fires every group at once. For a quick debug, set TG-01 to 1 user and enable **View Results Tree**. Use the GUI for building and debugging only; run real tests from the command line.

## 3. Run the tests (command line)

From the `swaglabs-perf` folder:

| Command | What it runs |
|---|---|
| `run-test.bat smoke` | 1 user, 1 min: checks everything works |
| `run-test.bat baseline` | 50 users, 5 min |
| `run-test.bat load150` | 150 users, 10 min |
| `run-test.bat load300` | 300 users, 10 min |
| `run-test.bat stress` | climbs to 500 users over 10 min, holds 5 min |
| `run-test.bat endurance` | 150 users, 60 min |

Each run creates `results\<profile>_<target>_<date-time>\` containing `results.jtl` (raw results), `jmeter.log`, and `report\index.html`, which is the **HTML Dashboard**. Open it in a browser.

To submit, copy each run's `report` folder into `reports\`, for example `reports\baseline\`, `reports\load150\`, `reports\load300\`, `reports\stress\` and `reports\endurance\`.

Change any setting without editing the .jmx by adding `-J` options to the JMeter command, for example `-Jendurance.duration=7200` (2 hours).

## 4. Heavy runs: use a local copy of Swag Labs

saucedemo.com is a public demo that other people use. The scripts ask for confirmation before `load300`, `stress` or `endurance` run against it. Unless your instructor approved the live site, run those against your own copy:

1. Install **Node.js 24** and **Git**.
2. In a separate folder (not inside `swaglabs-perf`):
   ```
   git clone https://github.com/saucelabs/sample-app-web.git
   cd sample-app-web
   npm ci
   npm run build
   npx vite preview --port 3000 --host 127.0.0.1
   ```
3. Leave that window open, then in another window: `run-test.bat stress local`

Note in your final report which target each run used.

## 5. CI/CD with GitHub Actions

1. Create a GitHub repository and push this folder to it (the `.github` folder must be at the top level).
2. Any push that changes `jmeter/` runs a 1-user **smoke** check on the live site.
3. For other runs: **Actions** tab → **Performance Tests** → **Run workflow** → choose profile and target. Heavy profiles always use the local copy, which the pipeline builds itself.
4. When the run finishes:
   - The run's summary page shows a results table and whether the goals were met.
   - **Artifacts** contains the HTML Dashboard to download.
   - The run is marked failed (red) if a 95th percentile is 2 s or more, or errors are above 1%.

## How the test maps to Swag Labs

Swag Labs is a single-page app hosted as static files on GitHub Pages. Login, sorting, the cart and checkout all run inside the browser, which only asks the server for pages and their files. So:

- Each step requests the page a browser loads for that screen, plus its scripts and styles. Paths use the `/?/page.html` form, because that is what GitHub Pages serves for a direct link (a plain `/inventory.html` returns 404 and then redirects).
- "Login" sets the `session-username` cookie, as the browser does, before loading the product list.
- There is no search box, so "product search" is covered by browsing the product list (sorting sends no request).
- With no database behind the site, bottlenecks will come from file size, network, hosting limits or caching.
