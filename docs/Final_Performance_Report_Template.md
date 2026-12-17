# Swag Labs: Final Performance Test Report

*Fill in every `[ ... ]` from your HTML Dashboards and the output of `scripts/check_results.py` and `scripts/compare_runs.py`.*

- **Author:** [ ]
- **Date:** [ ]
- **JMeter version:** 5.6.3
- **Target:** [ local copy (sample-app-web, commit ___) / www.saucedemo.com ]

## 1. Summary

[ 3-4 sentences: which goals were met, where the site broke, the biggest slowdown. ]

| Goal | Target | Result | Met? | Evidence |
|---|---|---|---|---|
| Response time (95th percentile, every step) | < 2 s | [ ] | [ ] | reports/load300 |
| Throughput | >= 500 requests/s | [ ] | [ ] | reports/throughput |
| Error rate at maximum load | <= 1 % | [ ] | [ ] | reports/stress |
| Scalability (50 → 150 → 300 users) | 95th at most doubles per level | [ ] | [ ] | compare_runs.py output |

## 2. What was tested

Swag Labs runs login, cart and checkout in the browser. The server only delivers files, so the test measures the requests each screen really makes:

- `T01_Open_Login_Page`: page HTML, app script, stylesheet (R01–R03)
- `T02_Login_View_Products`: six product images (R04)
- `T03_Checkout_Complete`: checkmark image (R05)
- Product details, cart and checkout steps 1–2 send no requests, so they appear as think time only.

## 3. Test runs

| Run | Users | Duration | Target | Date and time | Report folder |
|---|---|---|---|---|---|
| Baseline | 50 | 5 min | [ ] | [ ] | reports/baseline |
| Load | 150 | 10 min | [ ] | [ ] | reports/load150 |
| Load | 300 | 10 min | [ ] | [ ] | reports/load300 |
| Stress | up to 500 | 15 min | [ ] | [ ] | reports/stress |
| Endurance | 150 | 60 min | [ ] | [ ] | reports/endurance |
| Throughput | 100, no think time | 5 min | [ ] | [ ] | reports/throughput |

**Load generator:** [ CPU, RAM, highest CPU % during runs ]

## 4. Key metrics per run

*Paste the first table that `check_results.py` prints for each run.*

### 4.1 Baseline (50 users)
[ table ]

### 4.2 Load (150 users)
[ table ]

### 4.3 Load (300 users)
[ table ]

### 4.4 Stress (up to 500 users)
[ table ]

**Breaking point:** [ users at which a 95th percentile passed 2 s or errors passed 1 % (Charts → Response Time vs Threads), or "not reached at 500 users" ]

### 4.5 Endurance (150 users, 60 min)
[ table ]

**Stable over time?** [ Charts → Over Time → Response Times Over Time: flat or rising? ]

### 4.6 Throughput
[ table and the requests/s reached ]

## 5. Scalability

*Paste the output of `compare_runs.py` for 50, 150 and 300 users.*

[ output ]

[ 1–2 sentences: gradual or sudden growth, and at which step. ]

## 6. Bottlenecks and root-cause analysis

1. **[ Problem ]**
   - Evidence: [ numbers / chart ]
   - Likely cause: [ e.g. app script size (R02 bytes), image sizes, hosting or local server limits, load generator CPU ]
   - Confidence: [ high / medium / low ]

## 7. Errors

| Error | Count | Step | When |
|---|---:|---|---|
| [ ] | | | |

## 8. Recommendations

- [ ]

## 9. CI/CD

- Pipeline: `.github/workflows/performance-tests.yml`
- Successful run: [ link ]
- Screenshot of the run summary: [ image ]