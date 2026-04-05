"""Tests for POST /pet - Create a new pet."""
import pytest

from helpers.assertions import assert_status_code, assert_json_content_type, assert_pet_fields


class TestCreatePetPositive:
    """Positive scenarios for creating a pet."""

    @pytest.mark.positive
    @pytest.mark.crud
    def test_create_pet_with_all_fields(self, client, pet_payload):
        """Verify a pet can be created with all fields populated."""
        payload = pet_payload()
        response = client.create_pet(payload)

        assert_status_code(response, 200)
        data = response.json()
        assert_pet_fields(data, {
            "id": payload["id"],
            "name": payload["name"],
            "status": payload["status"],
            "category": {"name": payload["category"]["name"]},
            "photoUrls": payload["photoUrls"],
        })
        assert data["tags"][0]["name"] == payload["tags"][0]["name"]

        client.delete_pet(data["id"])

    @pytest.mark.positive
    @pytest.mark.crud
    def test_create_pet_with_required_fields_only(self, client, pet_payload):
        """Verify a pet can be created with only required fields (name, photoUrls)."""
        payload = pet_payload()
        minimal_payload = {
            "id": payload["id"],
            "name": "MinimalPet",
            "photoUrls": ["https://example.com/photo.jpg"],
        }
        response = client.create_pet(minimal_payload)

        assert_status_code(response, 200)
        data = response.json()
        assert data["name"] == "MinimalPet"
        assert data["photoUrls"] == ["https://example.com/photo.jpg"]

        client.delete_pet(data["id"])

    @pytest.mark.positive
    @pytest.mark.crud
    @pytest.mark.parametrize("status", ["available", "pending", "sold"])
    def test_create_pet_with_valid_status(self, client, pet_payload, status):
        """Verify a pet can be created with each valid status value."""
        payload = pet_payload(status=status)
        response = client.create_pet(payload)

        assert_status_code(response, 200)
        assert response.json()["status"] == status

        client.delete_pet(payload["id"])

    @pytest.mark.positive
    @pytest.mark.crud
    def test_create_pet_with_multiple_tags(self, client, pet_payload):
        """Verify a pet can be created with multiple tags."""
        tags = [
            {"id": 1, "name": "friendly"},
            {"id": 2, "name": "trained"},
            {"id": 3, "name": "vaccinated"},
        ]
        payload = pet_payload(tags=tags)
        response = client.create_pet(payload)

        assert_status_code(response, 200)
        assert len(response.json()["tags"]) == 3

        client.delete_pet(payload["id"])

    @pytest.mark.positive
    @pytest.mark.crud
    def test_create_pet_with_multiple_photo_urls(self, client, pet_payload):
        """Verify a pet can be created with multiple photo URLs."""
        photos = [
            "https://example.com/photo1.jpg",
            "https://example.com/photo2.jpg",
        ]
        payload = pet_payload(photoUrls=photos)
        response = client.create_pet(payload)

        assert_status_code(response, 200)
        assert len(response.json()["photoUrls"]) == 2

        client.delete_pet(payload["id"])

    @pytest.mark.positive
    @pytest.mark.crud
    def test_create_pet_response_content_type(self, client, pet_payload):
        """Verify the response Content-Type is application/json."""
        payload = pet_payload()
        response = client.create_pet(payload)

        assert_status_code(response, 200)
        assert_json_content_type(response)

        client.delete_pet(payload["id"])


class TestCreatePetNegative:
    """Negative scenarios for creating a pet."""

    @pytest.mark.negative
    @pytest.mark.crud
    def test_create_pet_with_empty_body(self, client):
        """Verify that sending an empty body returns an error."""
        response = client.raw_request(
            "POST", "/pet", data="",
            headers={"Content-Type": "application/json"},
        )
        assert_status_code(response, (400, 405, 500))

    @pytest.mark.negative
    @pytest.mark.crud
    def test_create_pet_with_invalid_json(self, client):
        """Verify that sending invalid JSON returns an error."""
        response = client.raw_request(
            "POST", "/pet", data="this is not json",
            headers={"Content-Type": "application/json"},
        )
        assert_status_code(response, (400, 405, 500))

    @pytest.mark.negative
    @pytest.mark.crud
    def test_create_pet_with_invalid_status_value(self, client, pet_payload):
        """Verify behavior when an invalid status value is provided."""
        payload = pet_payload(status="invalid_status")
        response = client.create_pet(payload)

        if response.status_code == 200:
            assert response.json()["status"] == "invalid_status"
            client.delete_pet(payload["id"])
        else:
            assert_status_code(response, (400, 405))

    @pytest.mark.negative
    @pytest.mark.crud
    def test_create_pet_with_negative_id(self, client, pet_payload):
        """Verify behavior when a negative ID is provided."""
        payload = pet_payload(id=-1)
        response = client.create_pet(payload)

        if response.status_code == 200:
            client.delete_pet(payload["id"])
        else:
            assert_status_code(response, (400, 405))

    @pytest.mark.negative
    @pytest.mark.crud
    def test_create_pet_with_string_id(self, client, pet_payload):
        """Verify behavior when ID is a string instead of integer."""
        payload = pet_payload()
        payload["id"] = "not_a_number"
        response = client.create_pet(payload)

        assert_status_code(response, (400, 405, 500))

    @pytest.mark.negative
    @pytest.mark.crud
    def test_create_pet_with_empty_name(self, client, pet_payload):
        """Verify behavior when name is an empty string."""
        payload = pet_payload(name="")
        response = client.create_pet(payload)

        if response.status_code == 200:
            client.delete_pet(payload["id"])
        else:
            assert_status_code(response, (400, 405))

    @pytest.mark.negative
    @pytest.mark.crud
    def test_create_pet_with_wrong_content_type(self, client):
        """Verify that sending wrong Content-Type returns an error."""
        response = client.raw_request(
            "POST", "/pet", data="name=Buddy",
            headers={"Content-Type": "text/plain"},
        )
        assert_status_code(response, (400, 405, 415, 500))
