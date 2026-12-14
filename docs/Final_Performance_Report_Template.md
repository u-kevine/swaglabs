# Swag Labs: Final Performance Test Report

*Fill in every `[ ... ]` after your runs. Take the numbers from each run's HTML Dashboard: the **Statistics** table on the first page, and the **Charts** menu for the graphs.*

- **Author:** [ your name ]
- **Date:** [ date ]
- **JMeter version:** 5.6.3
- **Test plan:** `jmeter/SwagLabs_Performance.jmx`

## 1. Summary

*Three or four sentences a non-technical reader can act on.*

[ Example: "Swag Labs met the 2-second goal for every step up to 300 users. Errors stayed at 0%. The site started to slow down at about ___ users in the stress test and passed 2 seconds at ___ users. The largest delay is the first page load, caused by the ___ KB script file." ]

**Goals at a glance**

| Goal | Target | Result | Met? |
|---|---|---|---|
| Response time (95th percentile, all steps) | < 2 s | [ ] | [ Yes / No ] |
| Throughput | 500 requests/s | [ highest reached ] | [ Yes / No ] |
| Error rate at maximum load | <= 1% | [ ] | [ Yes / No ] |
| Scalability (50 → 150 → 300 users) | gradual change | [ ] | [ Yes / No ] |

## 2. Test runs

| Run | Users | Duration | Target (live / local) | Date and time | Report folder |
|---|---|---|---|---|---|
| Baseline | 50 | 5 min | [ ] | [ ] | reports/baseline |
| Load | 150 | 10 min | [ ] | [ ] | reports/load150 |
| Load | 300 | 10 min | [ ] | [ ] | reports/load300 |
| Stress | up to 500 | 15 min | [ ] | [ ] | reports/stress |
| Endurance | 150 | 60 min | [ ] | [ ] | reports/endurance |

**Load generator:** [ computer, CPU, RAM, internet speed; highest CPU % seen during runs ]

## 3. Key metrics per run

*Fill one table per run; copy the rows from the dashboard's Statistics table. "90th / 95th" are the times that 90% / 95% of requests were faster than.*

### 3.1 Baseline (50 users)

| Step | Samples | Avg (ms) | 90th (ms) | 95th (ms) | Throughput (req/s) | Errors (%) |
|---|---:|---:|---:|---:|---:|---:|
| 01_Open_Login_Page | | | | | | |
| 02_Login_Browse_Products | | | | | | |
| 03_View_Product_Details | | | | | | |
| 04_Add_To_Cart_View_Cart | | | | | | |
| 05_Checkout_Your_Information | | | | | | |
| 06_Checkout_Overview | | | | | | |
| 07_Checkout_Complete | | | | | | |
| TX_Checkout_Process | | | | | | |
| **Total** | | | | | | |

### 3.2 Load (150 users)
[ same table ]

### 3.3 Load (300 users)
[ same table ]

### 3.4 Stress (up to 500 users)
[ same table ]

- **Breaking point:** [ number of users when the 95th percentile passed 2 s or errors passed 1%; see *Charts > Response Times > Response Time vs Threads*. If none, write "not reached at 500 users". ]

### 3.5 Endurance (150 users, 60 min)
[ same table ]

- **Stable over time?** [ Did response time or errors creep up? See *Charts > Over Time > Response Times Over Time*. ]

## 4. Comparison across load levels

| Users | Avg (ms) | 95th (ms) | Throughput (req/s) | Errors (%) |
|---|---:|---:|---:|---:|
| 50 | | | | |
| 150 | | | | |
| 300 | | | | |
| 500 (stress peak) | | | | |

[ One or two sentences: does response time grow gradually or jump? ]

## 5. Bottlenecks and root-cause analysis

*For each problem: what you saw, the evidence (chart or numbers), the likely cause, and how sure you are.*

1. **[ Problem ]:** [ e.g. "01_Open_Login_Page is the slowest step (95th = ___ ms)" ]
   - Evidence: [ chart / numbers ]
   - Likely cause: [ e.g. large JavaScript bundle downloaded on the first visit; network latency to the hosting server; hosting rate limits (HTTP 429 errors); our own internet connection ]
   - Confidence: [ high / medium / low ]

Swag Labs is a static site with no database, so causes such as slow database queries don't apply here.

## 6. Errors

| Error (response code / message) | Count | Step | When it happened |
|---|---:|---|---|
| [ ] | | | |

[ From the dashboard's *Errors* and *Top 5 Errors by sampler* tables. Write "No errors" if there were none. ]

## 7. Recommendations

- [ e.g. compress or split the JavaScript bundle; set longer cache times; use a CDN; repeat the stress test from a faster machine ]

## 8. CI/CD

- Pipeline: GitHub Actions, `.github/workflows/performance-tests.yml`
- Link to a successful run: [ URL ]
- What it does: runs the chosen load profile, saves the HTML Dashboard as an artifact, and fails the run if a goal is missed.

## 9. Appendix

- HTML Dashboard reports: `reports/` folder
- Test plan document: [ link ]
- Raw results: `results.jtl` from each run
