# n11.com Search Module — Test Scenarios

## Overview

| Item        | Detail                                              |
|-------------|-----------------------------------------------------|
| **Target**  | `https://www.n11.com` — header search functionality |
| **Tool**    | Locust 2.29+ (Python)                               |
| **Scope**   | Search request, result listing, pagination, sorting |

---

## Test Scenarios

| ID  | Scenario                  | Type     | Input Examples                          | Expected Behavior                                    | Locust Tag     |
|-----|---------------------------|----------|-----------------------------------------|------------------------------------------------------|----------------|
| S01 | Valid product search      | Positive | `laptop`, `telefon`, `samsung galaxy`   | HTTP 200; search results rendered on page            | `positive`     |
| S02 | Empty search query        | Negative | `""`, `"   "`                           | Graceful response (200/302); no server error (5xx)   | `negative`     |
| S03 | Special characters search | Negative | `laptop&tablet`, `' OR 1=1 --`         | No 5xx; input properly escaped/sanitized             | `negative`     |
| S04 | Long query string         | Boundary | 500-character string (`"aaa...a"`)      | No 5xx; 200, 400, or 414 accepted                   | `boundary`     |
| S05 | Turkish character search  | Unicode  | `çanta`, `gözlük`, `şarj aleti`        | HTTP 200; correct results for Turkish terms          | `unicode`      |
| S06 | No-results search         | Negative | `xyznonexistent12345`                   | HTTP 200; "sonuç bulunamadı" message displayed       | `negative`     |
| S07 | Pagination                | Functional | Valid term + `pg=2`, `pg=3`           | HTTP 200 on each page; results differ between pages  | `pagination`   |
| S08 | Sorting                   | Functional | Valid term + `srt=PRICE_LOW`          | HTTP 200; results ordered by selected sort           | `sorting`      |
| S09 | Full user journey (E2E)   | E2E      | Homepage → Search → Paginate           | All steps return 200; session maintained             | `user_journey` |

---

## Scenario Details

### S01 — Valid Product Search
**Objective:** Confirm the search endpoint returns results for common product queries.
**Steps:**
1. Send `GET /arama?q={term}` with a randomly selected valid term.
2. Validate HTTP 200 response.
3. Optionally verify response body contains result indicators.

**Pass criteria:** Status 200, response time within acceptable thresholds.

---

### S02 — Empty Search Query
**Objective:** Verify the application handles blank input without crashing.
**Steps:**
1. Send `GET /arama?q=` (empty) and `GET /arama?q=%20%20%20` (whitespace).
2. Accept 200 or 302 (redirect to homepage).

**Pass criteria:** No 5xx errors; graceful handling.

---

### S03 — Special Characters Search
**Objective:** Ensure user input is properly sanitized — no injection vulnerabilities surface as server errors.
**Steps:**
1. Send queries containing `&`, `<>`, `%20`, and SQL injection patterns.
2. All special characters are URL-encoded before sending.

**Pass criteria:** No 5xx errors; 200, 302, or 400 accepted.

---

### S04 — Long Query String
**Objective:** Test server behavior with an abnormally long query.
**Steps:**
1. Send `GET /arama?q={"a" * 500}`.
2. Accept 200, 400 (bad request), or 414 (URI too long).

**Pass criteria:** No 5xx errors.

---

### S05 — Turkish Character Search
**Objective:** Validate proper UTF-8 encoding for Turkish-specific characters (ç, ş, ğ, ö, ü, ı).
**Steps:**
1. Send queries with Turkish terms (`çanta`, `gözlük`, `şarj aleti`, `öğütücü`).
2. Terms are URL-encoded via `urllib.parse.quote`.

**Pass criteria:** Status 200; results match the Turkish terms.

---

### S06 — No-Results Search
**Objective:** Confirm the search gracefully displays a "no results" state.
**Steps:**
1. Send a query with a nonsensical term (`xyznonexistent12345`).
2. Validate HTTP 200 response.
3. Optionally verify "sonuç bulunamadı" text in the response body.

**Pass criteria:** Status 200; no server errors.

---

### S07 — Pagination
**Objective:** Verify that paginating through search results works correctly.
**Steps:**
1. Search a valid term (page 1).
2. Request pages 2 and 3 via `&pg=2`, `&pg=3`.
3. Validate each page returns HTTP 200.

**Pass criteria:** All pages return 200; no errors on subsequent pages.

---

### S08 — Sorting
**Objective:** Confirm the sort parameter is accepted and does not cause errors.
**Steps:**
1. Search a valid term with `&srt=PRICE_LOW` or `&srt=PRICE_HIGH`.
2. Validate HTTP 200 response.

**Pass criteria:** Status 200; response contains sorted results.

---

### S09 — Full User Journey (E2E)
**Objective:** Simulate a complete user flow from landing to browsing results.
**Steps:**
1. `GET /` — Visit homepage (establish session).
2. `GET /arama?q={term}` — Perform a search.
3. `GET /arama?q={term}&pg=2` — Navigate to page 2.
4. `GET /arama?q={term}&pg=3` — Navigate to page 3.

**Pass criteria:** All steps return 200; session cookies are maintained throughout.

---

## Metrics Tracked

| Metric                    | Description                                      |
|---------------------------|--------------------------------------------------|
| Median Response Time      | 50th percentile latency                          |
| 95th Percentile (p95)     | Latency at the 95th percentile                   |
| 99th Percentile (p99)     | Tail latency                                     |
| Requests/sec (RPS)        | Throughput                                       |
| Failure Rate (%)          | Percentage of failed requests                    |
| Content Size              | Response body size                               |
| Custom Failures           | Anti-bot blocks (403), missing content, 5xx      |

---

## Running Specific Scenarios

```bash
# All scenarios (default)
locust

# Only positive search tests
locust --tags positive

# Only negative/edge-case tests
locust --tags negative

# Only pagination tests
locust --tags pagination

# Exclude the E2E journey
locust --exclude-tags user_journey
```
