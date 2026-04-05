"""
Centralized configuration for n11.com search module load tests.

All test data, headers, and validation markers are defined here
to keep the locustfile focused on test logic.
"""

from __future__ import annotations

# Realistic browser headers to avoid anti-bot blocking (403)
DEFAULT_HEADERS: dict[str, str] = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/123.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;"
        "q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8"
    ),
    "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Cache-Control": "no-cache",
}

# Categorized search terms for different test scenarios
SEARCH_TERMS: dict[str, list[str]] = {
    "valid": [
        "laptop",
        "telefon",
        "kulaklık",
        "ayakkabı",
        "samsung galaxy",
        "iphone 15",
    ],
    "single_char": ["a", "1"],
    "special_characters": [
        "laptop&tablet",
        "telefon<>",
        "ürün%20test",
        "' OR 1=1 --",
    ],
    "empty": ["", "   "],
    "long_query": ["a" * 500],
    "turkish_chars": [
        "çanta",
        "gözlük",
        "şarj aleti",
        "öğütücü",
    ],
    "no_results_expected": [
        "xyznonexistent12345",
        "qwertyuiopasdf",
    ],
}

# Pagination configuration
PAGINATION: dict[str, str | int] = {
    "param_name": "pg",
    "max_pages": 3,
}

# Sort options available on n11.com search results
SORT_OPTIONS: list[str] = [
    "PRICE_LOW",
    "PRICE_HIGH",
]

# Response body markers for validation
VALIDATION: dict[str, str] = {
    "results_indicator": "resultCount",
    "no_results_indicator": "sonuç bulunamadı",
    "homepage_indicator": "n11.com",
}
