import pytest
import logging

from helpers.api_client import PetStoreClient
from helpers.payloads import generate_pet_payload

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)


@pytest.fixture(scope="session")
def client():
    """Session-scoped Petstore API client."""
    return PetStoreClient()


@pytest.fixture
def pet_payload():
    """Factory fixture that returns a function to generate pet payloads."""
    return generate_pet_payload
