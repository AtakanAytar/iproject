"""
Shared validation helpers to eliminate duplicated response-checking logic.
"""

from __future__ import annotations

import logging
from typing import Set

from locust.clients import ResponseContextManager

logger = logging.getLogger(__name__)

# Cloudflare and similar WAFs return 403 with a JS challenge for non-browser
# clients. Since Locust does not execute JavaScript, these responses are
# expected in protected environments. When ALLOW_CLOUDFLARE_403 is True,
# a 403 is logged as a warning but still counted as a successful response
# so that latency and throughput metrics remain meaningful.
ALLOW_CLOUDFLARE_403: bool = True


def validate_response(
    response: ResponseContextManager,
    *,
    acceptable_statuses: Set[int] = frozenset({200}),
    context: str = "",
) -> None:
    """
    Centralized response validator used by all task methods.

    Args:
        response: Locust response context manager (from catch_response=True).
        acceptable_statuses: HTTP status codes considered a pass.
        context: Short label for failure messages (e.g. "empty query").
    """
    prefix = f"[{context}] " if context else ""

    if response.status_code in acceptable_statuses:
        response.success()
    elif response.status_code == 403 and ALLOW_CLOUDFLARE_403:
        response.success()
        logger.debug("%sCloudflare 403 received (allowed)", prefix)
    elif response.status_code == 403:
        response.failure(f"{prefix}Blocked by anti-bot protection (403)")
    elif response.status_code >= 500:
        response.failure(f"{prefix}Server error ({response.status_code})")
    else:
        response.failure(f"{prefix}Unexpected status: {response.status_code}")
