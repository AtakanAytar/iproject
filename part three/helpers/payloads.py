import random


def generate_pet_payload(**overrides):
    """Generate a pet payload with sensible defaults. Override any field via kwargs."""
    pet_id = overrides.pop("id", random.randint(100000, 999999))
    payload = {
        "id": pet_id,
        "category": {"id": 1, "name": "Dogs"},
        "name": "Buddy",
        "photoUrls": ["https://example.com/buddy.jpg"],
        "tags": [{"id": 1, "name": "friendly"}],
        "status": "available",
    }
    payload.update(overrides)
    return payload
