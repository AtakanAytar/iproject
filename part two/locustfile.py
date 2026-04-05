"""
n11.com Search Module - Load & Functional Test Suite

Tests the search functionality in the n11.com header, including:
- Valid product searches with result validation
- Edge cases (empty, special characters, single character, long queries)
- Turkish character encoding
- Pagination through search results
- Sorting search results
- End-to-end user journey (homepage -> search -> paginate)

Usage:
    locust                          # uses locust.conf defaults
    locust --tags positive          # run only positive search tests
    locust --tags negative          # run only negative/edge-case tests
    locust -u 10 -r 2 -t 5m        # scale up to 10 users
"""

from __future__ import annotations

import logging
import random
from urllib.parse import quote

from locust import HttpUser, SequentialTaskSet, between, events, tag, task

from config import (
    DEFAULT_HEADERS,
    PAGINATION,
    SEARCH_TERMS,
    SORT_OPTIONS,
    VALIDATION,
)
from tests.helpers import ALLOW_CLOUDFLARE_403, validate_response

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Event listeners
# ---------------------------------------------------------------------------

@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    logger.info(
        "Starting n11.com search load test | Users: %s | Host: %s",
        environment.parsed_options.num_users if environment.parsed_options else "N/A",
        environment.host,
    )


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    logger.info("Load test completed.")


# ---------------------------------------------------------------------------
# Sequential user journey: Homepage -> Search -> Paginate
# ---------------------------------------------------------------------------

class SearchFlowTaskSet(SequentialTaskSet):
    """Models a realistic user journey through the search flow."""

    _search_term: str | None = None

    @tag("user_journey")
    @task
    def visit_homepage(self):
        """Step 1: User lands on the homepage."""
        with self.client.get("/", name="/homepage", catch_response=True) as resp:
            validate_response(resp, context="homepage")

    @tag("user_journey")
    @task
    def perform_search(self):
        """Step 2: User types a search term and submits."""
        self._search_term = random.choice(SEARCH_TERMS["valid"])
        with self.client.get(
            f"/arama?q={quote(self._search_term)}",
            name="/arama?q=[search_term]",
            catch_response=True,
        ) as resp:
            validate_response(resp, context="user_journey search")

    @tag("user_journey")
    @task
    def paginate_results(self):
        """Step 3: User browses through result pages."""
        if not self._search_term:
            self.interrupt()
            return

        encoded = quote(self._search_term)
        param = PAGINATION["param_name"]

        for page in range(2, PAGINATION["max_pages"] + 1):
            with self.client.get(
                f"/arama?q={encoded}&{param}={page}",
                name=f"/arama?q=[term]&{param}=[page]",
                catch_response=True,
            ) as resp:
                validate_response(resp, context=f"pagination page {page}")

        self.interrupt()


# ---------------------------------------------------------------------------
# Main user class
# ---------------------------------------------------------------------------

class N11SearchUser(HttpUser):
    """
    Simulates a user interacting with n11.com's search functionality.

    Task weights reflect realistic usage patterns:
    - Valid searches are most frequent (weight 3)
    - Pagination and Turkish chars moderately frequent (weight 2)
    - Edge cases occur less often (weight 1)
    """

    wait_time = between(2, 5)
    tasks = {SearchFlowTaskSet: 1}

    def on_start(self):
        """Initialize session with realistic browser headers."""
        self.client.headers.update(DEFAULT_HEADERS)
        with self.client.get(
            "/", name="/session_init", catch_response=True
        ) as resp:
            validate_response(resp, context="session init")

    # -- Positive scenarios ------------------------------------------------

    @tag("positive")
    @task(3)
    def search_valid_term(self):
        """Search for a commonly purchased product."""
        term = random.choice(SEARCH_TERMS["valid"])
        with self.client.get(
            f"/arama?q={quote(term)}",
            name="/arama?q=[valid_search]",
            catch_response=True,
        ) as resp:
            validate_response(resp, context="valid search")

    @tag("positive")
    @task(1)
    def search_single_char(self):
        """Search with a single character to test minimal input."""
        term = random.choice(SEARCH_TERMS["single_char"])
        with self.client.get(
            f"/arama?q={quote(term)}",
            name="/arama?q=[single_char]",
            catch_response=True,
        ) as resp:
            validate_response(
                resp,
                acceptable_statuses={200, 302},
                context="single char search",
            )

    # -- Unicode / Turkish characters --------------------------------------

    @tag("unicode")
    @task(2)
    def search_turkish_chars(self):
        """Verify the search handles Turkish-specific characters correctly."""
        term = random.choice(SEARCH_TERMS["turkish_chars"])
        with self.client.get(
            f"/arama?q={quote(term)}",
            name="/arama?q=[turkish_chars]",
            catch_response=True,
        ) as resp:
            validate_response(resp, context="turkish chars")

    # -- Negative scenarios ------------------------------------------------

    @tag("negative")
    @task(1)
    def search_empty_query(self):
        """Submit an empty or whitespace-only search query."""
        term = random.choice(SEARCH_TERMS["empty"])
        with self.client.get(
            f"/arama?q={quote(term)}",
            name="/arama?q=[empty]",
            catch_response=True,
        ) as resp:
            validate_response(
                resp,
                acceptable_statuses={200, 302},
                context="empty query",
            )

    @tag("negative")
    @task(1)
    def search_special_characters(self):
        """Submit queries with special/injection characters."""
        term = random.choice(SEARCH_TERMS["special_characters"])
        with self.client.get(
            f"/arama?q={quote(term, safe='')}",
            name="/arama?q=[special_chars]",
            catch_response=True,
        ) as resp:
            validate_response(
                resp,
                acceptable_statuses={200, 302, 400},
                context="special chars",
            )

    @tag("negative")
    @task(1)
    def search_no_results(self):
        """Search for a term expected to yield zero results."""
        term = random.choice(SEARCH_TERMS["no_results_expected"])
        with self.client.get(
            f"/arama?q={term}",
            name="/arama?q=[no_results]",
            catch_response=True,
        ) as resp:
            validate_response(resp, context="no results expected")

    # -- Boundary scenarios ------------------------------------------------

    @tag("boundary")
    @task(1)
    def search_long_query(self):
        """Submit an excessively long search query (500 chars)."""
        term = SEARCH_TERMS["long_query"][0]
        with self.client.get(
            f"/arama?q={term}",
            name="/arama?q=[long_query]",
            catch_response=True,
        ) as resp:
            validate_response(
                resp,
                acceptable_statuses={200, 302, 400, 414},
                context="long query",
            )

    # -- Pagination --------------------------------------------------------

    @tag("pagination")
    @task(2)
    def search_and_paginate(self):
        """Search for a product and navigate through result pages."""
        term = random.choice(SEARCH_TERMS["valid"])
        encoded = quote(term)
        param = PAGINATION["param_name"]

        with self.client.get(
            f"/arama?q={encoded}",
            name="/arama?q=[term]_page1",
            catch_response=True,
        ) as resp:
            validate_response(resp, context="pagination page 1")

        for page in range(2, PAGINATION["max_pages"] + 1):
            with self.client.get(
                f"/arama?q={encoded}&{param}={page}",
                name=f"/arama?q=[term]&{param}=[page]",
                catch_response=True,
            ) as resp:
                validate_response(resp, context=f"pagination page {page}")

    # -- Sorting -----------------------------------------------------------

    @tag("sorting")
    @task(1)
    def search_with_sorting(self):
        """Search and apply a sort filter to the results."""
        term = random.choice(SEARCH_TERMS["valid"])
        sort_option = random.choice(SORT_OPTIONS)
        with self.client.get(
            f"/arama?q={quote(term)}&srt={sort_option}",
            name="/arama?q=[term]&srt=[sort]",
            catch_response=True,
        ) as resp:
            validate_response(resp, context="sorted search")
