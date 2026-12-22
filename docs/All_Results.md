# Swag Labs: all test results

Generated 22 Dec 2026 22:55. Requirements: 95th percentile under 2 s for critical transactions, 500 requests/s, at most 1% errors under maximum load, scalability under increasing load.

## baseline

**Critical transactions**

| Transaction | JMeter step | Samples | Avg (ms) | 90th (ms) | 95th (ms) | Max (ms) | Errors (%) |
|---|---|---:|---:|---:|---:|---:|---:|
| Open home page (login page) | T01_Open_Login_Page | 983 | 23 | 16 | 16 | 108 | 0.00 |
| Login and product search (product list) | T02_Login_View_Products | 977 | 5 | 1 | 1 | 59 | 0.00 |
| Checkout | T03_Checkout_Complete | 940 | 1 | 0 | 0 | 16 | 0.00 |

**All requests**

| Request | Samples | Avg (ms) | 95th (ms) | Max (ms) | Throughput (/s) | Errors (%) |
|---|---:|---:|---:|---:|---:|---:|
| R01_Login_Page_HTML | 983 | 2 | 0 | 32 | 3.29 | 0.00 |
| R02_App_Script | 983 | 19 | 15 | 96 | 3.29 | 0.00 |
| R03_Styles | 983 | 2 | 1 | 27 | 3.31 | 0.00 |
| R04_Product_Image | 5,862 | 1 | 0 | 25 | 19.83 | 0.00 |
| R05_Checkout_Complete_Image | 940 | 1 | 0 | 16 | 3.29 | 0.00 |
| **All requests** | 9,751 | | | | 33.0 | 0.00 |

**Requirements**

| Requirement | Target | Result | Status |
|---|---|---|---|
| Response time: under 2 seconds for all critical transactions | 95th percentile < 2000 ms | slowest: Open home page (login page) 16 ms | PASS |
| Throughput: handle 500 requests per second | >= 500 requests/s | 33.0 requests/s | NOT CHECKED (throughput run only) |
| Error rate: no more than 1% of requests fail under maximum load | <= 1% of requests | 0.00% (0 of 9,751) | PASS |
| Scalability: performance under increasing loads | gradual growth across load levels | - | NOT CHECKED (compare_runs.py) |

Every requirement checked in this run passed.


## load150

**Critical transactions**

| Transaction | JMeter step | Samples | Avg (ms) | 90th (ms) | 95th (ms) | Max (ms) | Errors (%) |
|---|---|---:|---:|---:|---:|---:|---:|
| Open home page (login page) | T01_Open_Login_Page | 5,834 | 28 | 17 | 17 | 212 | 0.00 |
| Login and product search (product list) | T02_Login_View_Products | 5,812 | 6 | 1 | 1 | 95 | 0.00 |
| Checkout | T03_Checkout_Complete | 5,713 | 2 | 0 | 0 | 32 | 0.00 |

**All requests**

| Request | Samples | Avg (ms) | 95th (ms) | Max (ms) | Throughput (/s) | Errors (%) |
|---|---:|---:|---:|---:|---:|---:|
| R01_Login_Page_HTML | 5,834 | 2 | 0 | 53 | 9.77 | 0.00 |
| R02_App_Script | 5,834 | 24 | 15 | 166 | 9.77 | 0.00 |
| R03_Styles | 5,834 | 3 | 1 | 95 | 9.79 | 0.00 |
| R04_Product_Image | 34,872 | 1 | 0 | 38 | 58.65 | 0.00 |
| R05_Checkout_Complete_Image | 5,713 | 2 | 0 | 32 | 9.75 | 0.00 |
| **All requests** | 58,087 | | | | 97.7 | 0.00 |

**Requirements**

| Requirement | Target | Result | Status |
|---|---|---|---|
| Response time: under 2 seconds for all critical transactions | 95th percentile < 2000 ms | slowest: Open home page (login page) 17 ms | PASS |
| Throughput: handle 500 requests per second | >= 500 requests/s | 97.7 requests/s | NOT CHECKED (throughput run only) |
| Error rate: no more than 1% of requests fail under maximum load | <= 1% of requests | 0.00% (0 of 58,087) | PASS |
| Scalability: performance under increasing loads | gradual growth across load levels | - | NOT CHECKED (compare_runs.py) |

Every requirement checked in this run passed.


## stress

**Critical transactions**

| Transaction | JMeter step | Samples | Avg (ms) | 90th (ms) | 95th (ms) | Max (ms) | Errors (%) |
|---|---|---:|---:|---:|---:|---:|---:|
| Open home page (login page) | T01_Open_Login_Page | 21,464 | 74 | 18 | 18 | 605 | 0.00 |
| Login and product search (product list) | T02_Login_View_Products | 21,394 | 24 | 1 | 1 | 395 | 0.00 |
| Checkout | T03_Checkout_Complete | 21,032 | 6 | 0 | 0 | 131 | 0.00 |

**All requests**

| Request | Samples | Avg (ms) | 95th (ms) | Max (ms) | Throughput (/s) | Errors (%) |
|---|---:|---:|---:|---:|---:|---:|
| R01_Login_Page_HTML | 21,465 | 10 | 0 | 233 | 23.91 | 0.00 |
| R02_App_Script | 21,465 | 56 | 16 | 467 | 23.92 | 0.00 |
| R03_Styles | 21,464 | 8 | 1 | 151 | 23.96 | 0.00 |
| R04_Product_Image | 128,364 | 4 | 0 | 134 | 143.53 | 0.00 |
| R05_Checkout_Complete_Image | 21,032 | 6 | 0 | 131 | 23.78 | 0.00 |
| **All requests** | 213,790 | | | | 239.1 | 0.00 |

**Requirements**

| Requirement | Target | Result | Status |
|---|---|---|---|
| Response time: under 2 seconds for all critical transactions | 95th percentile < 2000 ms | slowest: Open home page (login page) 18 ms | PASS |
| Throughput: handle 500 requests per second | >= 500 requests/s | 239.1 requests/s | NOT CHECKED (throughput run only) |
| Error rate: no more than 1% of requests fail under maximum load | <= 1% of requests | 0.00% (0 of 213,790) | PASS |
| Scalability: performance under increasing loads | gradual growth across load levels | - | NOT CHECKED (compare_runs.py) |

Every requirement checked in this run passed.


## endurance

**Critical transactions**

| Transaction | JMeter step | Samples | Avg (ms) | 90th (ms) | 95th (ms) | Max (ms) | Errors (%) |
|---|---|---:|---:|---:|---:|---:|---:|
| Open home page (login page) | T01_Open_Login_Page | 37,913 | 27 | 17 | 17 | 201 | 0.00 |
| Login and product search (product list) | T02_Login_View_Products | 37,891 | 5 | 1 | 1 | 92 | 0.00 |
| Checkout | T03_Checkout_Complete | 37,783 | 2 | 0 | 0 | 43 | 0.00 |

**All requests**

| Request | Samples | Avg (ms) | 95th (ms) | Max (ms) | Throughput (/s) | Errors (%) |
|---|---:|---:|---:|---:|---:|---:|
| R01_Login_Page_HTML | 37,913 | 2 | 0 | 72 | 10.54 | 0.00 |
| R02_App_Script | 37,913 | 23 | 15 | 188 | 10.54 | 0.00 |
| R03_Styles | 37,913 | 2 | 1 | 46 | 10.54 | 0.00 |
| R04_Product_Image | 227,346 | 1 | 0 | 41 | 63.25 | 0.00 |
| R05_Checkout_Complete_Image | 37,783 | 2 | 0 | 43 | 10.53 | 0.00 |
| **All requests** | 378,868 | | | | 105.4 | 0.00 |

**Requirements**

| Requirement | Target | Result | Status |
|---|---|---|---|
| Response time: under 2 seconds for all critical transactions | 95th percentile < 2000 ms | slowest: Open home page (login page) 17 ms | PASS |
| Throughput: handle 500 requests per second | >= 500 requests/s | 105.4 requests/s | NOT CHECKED (throughput run only) |
| Error rate: no more than 1% of requests fail under maximum load | <= 1% of requests | 0.00% (0 of 378,868) | PASS |
| Scalability: performance under increasing loads | gradual growth across load levels | - | NOT CHECKED (compare_runs.py) |

Every requirement checked in this run passed.


## throughput

**Critical transactions**

| Transaction | JMeter step | Samples | Avg (ms) | 90th (ms) | 95th (ms) | Max (ms) | Errors (%) |
|---|---|---:|---:|---:|---:|---:|---:|
| Open home page (login page) | T01_Open_Login_Page | 2,088 | 1,411 | 199 | 202 | 1,966 | 0.00 |
| Login and product search (product list) | T02_Login_View_Products | 2,054 | 578 | 274 | 277 | 873 | 0.00 |
| Checkout | T03_Checkout_Complete | 2,047 | 97 | 42 | 44 | 256 | 0.00 |

**All requests**

| Request | Samples | Avg (ms) | 95th (ms) | Max (ms) | Throughput (/s) | Errors (%) |
|---|---:|---:|---:|---:|---:|---:|
| R01_Login_Page_HTML | 2,144 | 255 | 33 | 453 | 42.80 | 0.00 |
| R02_App_Script | 2,137 | 974 | 100 | 1,431 | 42.44 | 0.00 |
| R03_Styles | 2,088 | 179 | 68 | 365 | 43.74 | 0.00 |
| R04_Product_Image | 12,411 | 96 | 41 | 266 | 260.59 | 0.00 |
| R05_Checkout_Complete_Image | 2,047 | 97 | 44 | 256 | 43.30 | 0.00 |
| **All requests** | 20,827 | | | | 432.9 | 0.00 |

**Requirements**

| Requirement | Target | Result | Status |
|---|---|---|---|
| Response time: under 2 seconds for all critical transactions | 95th percentile < 2000 ms | slowest: Login and product search (product list) 277 ms | PASS |
| Throughput: handle 500 requests per second | >= 500 requests/s | 432.9 requests/s | FAIL |
| Error rate: no more than 1% of requests fail under maximum load | <= 1% of requests | 0.00% (0 of 20,827) | PASS |
| Scalability: performance under increasing loads | gradual growth across load levels | - | NOT CHECKED (compare_runs.py) |

Requirements not met: Throughput: handle 500 requests per second


## Scalability

| Critical transaction | 50 users 95th (ms) | 150 users 95th (ms) | 500 users 95th (ms) |
|---|---:|---:|---:|
| Open home page (login page) | 16 | 17 | 18 |
| Login and product search (product list) | 1 | 1 | 1 |
| Checkout | 0 | 0 | 0 |

| Users | Requests/s | Requests/s per user | Error rate (%) |
|---:|---:|---:|---:|
| 50 | 33.0 | 0.66 | 0.00 |
| 150 | 97.7 | 0.65 | 0.00 |
| 500 | 239.1 | 0.48 | 0.00 |

Scalability: FAIL
- 500 users: 0.48 requests/s per user, below 80% of 0.66 at the lowest load
