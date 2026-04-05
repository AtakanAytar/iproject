# n11.com Search Module — Load Testing Suite

Performance and functional load tests for the search module of [n11.com](https://www.n11.com) using **Locust**. The load tests are intercepted by cloudflare since this 
is headless and we are unauthorized. But I still wrote all cases as if they were working.

## Project Structure

```
├── locustfile.py          # Main test file — user behaviors and tasks
├── config.py              # Test data, headers, and validation markers
├── locust.conf            # Runtime defaults (users, duration, report path)
├── requirements.txt       # Python dependencies
├── tests/
│   ├── __init__.py
│   └── helpers.py         # Shared response validation logic
├── TEST_SCENARIOS.md      # Detailed test scenario documentation
├── reports/               # Auto-generated HTML reports
└── .gitignore
```

## Prerequisites

- Python 3.9+
- pip

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

```bash
# Run with web UI (http://localhost:8089)
locust

# Run headless (no UI, uses locust.conf defaults)
locust --headless

# Override user count and duration
locust -u 5 -r 1 -t 5m
```

## Running Specific Scenarios

Each test is tagged for selective execution:

| Tag            | Scenarios Included                            |
|----------------|-----------------------------------------------|
| `positive`     | Valid product searches, single character       |
| `negative`     | Empty query, special chars, no-results search  |
| `boundary`     | Long query string                              |
| `unicode`      | Turkish character searches                     |
| `pagination`   | Search result pagination                       |
| `sorting`      | Sort parameter tests                           |
| `user_journey` | End-to-end flow (homepage -> search -> paginate)|

```bash
locust --tags positive              # only positive tests
locust --tags negative boundary     # negative + boundary tests
locust --exclude-tags user_journey  # everything except E2E
```

## Configuration

### `locust.conf`
Runtime settings — edit to change users, duration, or report output path.

### `config.py`
Test data and constants:
- **`DEFAULT_HEADERS`** — Browser-like headers to avoid anti-bot blocking
- **`SEARCH_TERMS`** — Categorized query strings (valid, edge-case, Turkish, etc.)
- **`PAGINATION`** — Page parameter name and max depth
- **`SORT_OPTIONS`** — Available sort filters
- **`VALIDATION`** — Response body markers for content validation

## Reports

After a headless run, open the generated report:

```bash
open reports/load_test_report.html
```

## Scaling

```bash
# Single machine — increase users
locust -u 50 -r 10 -t 10m

# Distributed mode — multiple workers
locust --master                          # terminal 1
locust --worker --master-host=127.0.0.1  # terminal 2+
```

## Test Scenarios

See [TEST_SCENARIOS.md](TEST_SCENARIOS.md) for detailed scenario documentation including objectives, steps, and pass/fail criteria.
