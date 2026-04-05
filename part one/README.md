# Insider One - Careers Page UI Test Automation

Selenium-based UI test suite for the [Insider One](https://insiderone.com/) careers page, built with Python, Pytest, and the Page Object Model pattern.

## Project Structure

```
├── config/
│   └── config.py                  # URLs, timeouts, and other constants
├── pages/
│   ├── base_page.py               # Base page object with reusable Selenium methods
│   ├── home_page.py               # Insider One home page interactions
│   ├── open_positions_page.py     # Careers open positions page interactions
│   └── lever_page.py              # Lever job portal page interactions
├── tests/
│   └── test_insider_careers.py    # Test suite (4 test cases)
├── screenshots/                   # Auto-captured screenshots on test failure
├── conftest.py                    # Pytest fixtures and hooks
├── pytest.ini                     # Pytest configuration
├── requirements.txt               # Python dependencies
└── README.md
```

## Prerequisites

- Python 3.10+
- Google Chrome or Mozilla Firefox

## Setup

```bash
pip install -r requirements.txt
```

## Running Tests

Run all tests:

```bash
pytest
```

Run with a specific browser:

```bash
pytest --browser chrome
pytest --browser firefox
```

Run a specific test:

```bash
pytest tests/test_insider_careers.py::TestInsiderCareers::test_home_page_is_opened
```

## Test Cases

| # | Test | Description |
|---|------|-------------|
| 1 | `test_home_page_is_opened` | Verifies the home page loads with header, hero, footer, capabilities, and call-to-action sections |
| 2 | `test_qa_department_redirects_to_lever` | Opens the careers page, clicks "See More", clicks the QA department link, and verifies redirect to `jobs.lever.co` |
| 3 | `test_department_cards_have_content` | Validates every department card has a title, description, and "Open Positions" link |
| 4 | `test_qa_jobs_content_and_apply` | Navigates from careers page to Lever QA page (no location filter), asserts each job's position contains "QA"/"Quality Assurance" and location contains "Istanbul", then clicks Apply and verifies the application form loads |

## Architecture

The project follows the **Page Object Model (POM)** pattern:

- **BasePage** — Common Selenium operations (find, click, scroll, hover, wait, window switching, cookie handling)
- **Page Objects** — Each page has its own class with locators and interaction methods
- **Tests** — Test methods only call page object methods, keeping test logic clean and readable
- **Config** — All URLs and timeouts are centralized in `config/config.py`

## Features

- Cross-browser support (Chrome / Firefox)
- Automatic screenshot capture on test failure (saved to `screenshots/`)
- Explicit waits throughout (no `time.sleep`)
- Smart waits for dynamically loaded content (JS-populated links)
