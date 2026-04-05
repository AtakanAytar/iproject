"""Reusable assertion helpers for API response validation."""


def assert_status_code(response, expected):
    """Assert the response status code matches one or more expected values."""
    if isinstance(expected, int):
        expected = (expected,)
    assert response.status_code in expected, (
        f"Expected status {expected}, got {response.status_code}. "
        f"Body: {response.text[:300]}"
    )


def assert_json_content_type(response):
    """Assert the response Content-Type is application/json."""
    content_type = response.headers.get("Content-Type", "")
    assert "application/json" in content_type, (
        f"Expected application/json Content-Type, got '{content_type}'"
    )


def assert_pet_fields(data, expected):
    """Assert that a pet response body matches the expected payload values."""
    for key, value in expected.items():
        assert key in data, f"Missing field '{key}' in response"
        if isinstance(value, dict):
            for sub_key, sub_value in value.items():
                assert data[key].get(sub_key) == sub_value, (
                    f"Field '{key}.{sub_key}': expected {sub_value}, got {data[key].get(sub_key)}"
                )
        elif isinstance(value, list) and value and isinstance(value[0], dict):
            for i, item in enumerate(value):
                for sub_key, sub_value in item.items():
                    assert data[key][i].get(sub_key) == sub_value
        else:
            assert data[key] == value, (
                f"Field '{key}': expected {value}, got {data[key]}"
            )
