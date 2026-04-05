import pytest


@pytest.fixture
def created_pet(client, pet_payload):
    """Creates a pet via the API and yields its data. Cleans up after the test."""
    payload = pet_payload()
    response = client.create_pet(payload)
    assert response.status_code == 200, f"Setup failed: could not create pet: {response.text}"
    pet_data = response.json()
    yield pet_data
    client.delete_pet(pet_data["id"])
