import os


class Config:
    """Centralized configuration for API tests."""

    BASE_URL = os.getenv("PETSTORE_BASE_URL", "https://petstore.swagger.io/v2")
    REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "30"))
    API_KEY = os.getenv("PETSTORE_API_KEY", "special-key")
