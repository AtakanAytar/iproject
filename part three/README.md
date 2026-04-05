# Petstore API Test Automation

Automated CRUD API tests for the [Swagger Petstore](https://petstore.swagger.io/) `/pet` endpoints using **pytest** and **Python**.

## Project Structure

```
├── config/
│   └── config.py                  # Environment-based configuration (base URL, timeouts, API key)
├── helpers/
│   ├── api_client.py              # Reusable HTTP client wrapper with request/response logging
│   ├── assertions.py              # Custom assertion helpers (status codes, JSON schema, field matching)
│   └── payloads.py                # Pet payload factory / data builder
├── tests/
│   └── pet/
│       ├── conftest.py            # Pet-specific fixtures (created_pet with auto-cleanup)
│       ├── test_create_pet.py     # POST /pet – 13 tests (6 positive, 7 negative)
│       ├── test_read_pet.py       # GET /pet/{id} & GET /pet/findByStatus – 14 tests (8 positive, 6 negative)
│       ├── test_update_pet.py     # PUT /pet & POST /pet/{id} – 13 tests (9 positive, 4 negative)
│       └── test_delete_pet.py     # DELETE /pet/{id} – 10 tests (5 positive, 5 negative)
├── conftest.py                    # Global fixtures (session-scoped API client, payload factory)
├── pytest.ini                     # Pytest settings, custom markers, logging config
├── requirements.txt               # Python dependencies
└── README.md
```

**58 tests total** across positive and negative scenarios.

## Setup

### Prerequisites

- Python 3.10+
- pip

### Installation

```bash
pip install -r requirements.txt
```

### Configuration

The test suite reads configuration from environment variables with sensible defaults:

| Variable             | Default                                | Description       |
|----------------------|----------------------------------------|-------------------|
| `PETSTORE_BASE_URL`  | `https://petstore.swagger.io/v2`       | API base URL      |
| `REQUEST_TIMEOUT`    | `30`                                   | Request timeout (seconds) |
| `PETSTORE_API_KEY`   | `special-key`                          | API key for auth  |

Example: run against a local instance:

```bash
PETSTORE_BASE_URL=http://localhost:8080/v2 pytest tests/ -v
```

## Running Tests

```bash
# All tests
pytest tests/ -v

# Positive scenarios only
pytest -m positive -v

# Negative scenarios only
pytest -m negative -v

# Specific CRUD operation
pytest tests/pet/test_create_pet.py -v

# Generate HTML report
pytest tests/ -v --html=report.html --self-contained-html
```

## Test Coverage

| Operation | Endpoint(s)                              | Positive | Negative |
|-----------|------------------------------------------|----------|----------|
| Create    | `POST /pet`                              | 6        | 7        |
| Read      | `GET /pet/{id}`, `GET /pet/findByStatus` | 8        | 6        |
| Update    | `PUT /pet`, `POST /pet/{id}`             | 9        | 4        |
| Delete    | `DELETE /pet/{id}`                        | 5        | 5        |

### Positive Scenarios Include

- Creating pets with all fields, required fields only, and each valid status (`@pytest.mark.parametrize`)
- Retrieving pets by ID and by status (single and multiple)
- Updating individual fields, multiple fields, and verifying persistence
- Deleting pets and confirming removal from subsequent GET and findByStatus calls

### Negative Scenarios Include

- Empty/malformed request bodies and invalid JSON
- Invalid, negative, zero, and extremely large IDs (`@pytest.mark.parametrize`)
- String IDs and special characters where integers are expected
- Missing required parameters and wrong Content-Type headers
- Operations on non-existent and already-deleted resources

## Architecture

| Layer | Purpose |
|-------|---------|
| `config/config.py` | Single source of truth for URLs, timeouts, and credentials. Reads from env vars for CI/CD flexibility. |
| `helpers/api_client.py` | `PetStoreClient` class wrapping `requests.Session` — all HTTP calls go through here with automatic logging. |
| `helpers/payloads.py` | `generate_pet_payload()` factory — produces unique pet data with overridable defaults. |
| `helpers/assertions.py` | `assert_status_code()`, `assert_json_content_type()`, `assert_pet_fields()` — reusable validators that produce clear failure messages. |
| `conftest.py` (root) | Session-scoped `client` fixture and `pet_payload` factory fixture. |
| `tests/pet/conftest.py` | `created_pet` fixture — creates a pet before the test and deletes it after. |

### Why this structure?

- **Scalable** — adding `/store` or `/user` endpoint tests means creating `tests/store/` or `tests/user/` with their own conftest
- **DRY** — no `requests.get(f"{base_url}/pet/...")` scattered across tests; the client handles URLs, logging, and timeouts
- **Configurable** — switch environments via env vars without touching code
- **Debuggable** — every request/response is logged with method, URL, payload, and status code

## Technologies

- **Python 3.12**
- **pytest** — test framework with markers and parametrize
- **requests** — HTTP client
- **pytest-html** — HTML report generation
