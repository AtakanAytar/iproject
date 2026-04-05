"""Tests for PUT /pet and POST /pet/{petId} - Update operations."""
import pytest

from helpers.assertions import assert_status_code


class TestUpdatePetPutPositive:
    """Positive scenarios for updating a pet via PUT /pet."""

    @pytest.mark.positive
    @pytest.mark.crud
    def test_update_pet_name(self, client, created_pet):
        """Verify that a pet's name can be updated."""
        updated = created_pet.copy()
        updated["name"] = "UpdatedBuddy"
        response = client.update_pet(updated)

        assert_status_code(response, 200)
        assert response.json()["name"] == "UpdatedBuddy"

    @pytest.mark.positive
    @pytest.mark.crud
    def test_update_pet_status(self, client, created_pet):
        """Verify that a pet's status can be updated."""
        updated = created_pet.copy()
        updated["status"] = "sold"
        response = client.update_pet(updated)

        assert_status_code(response, 200)
        assert response.json()["status"] == "sold"

    @pytest.mark.positive
    @pytest.mark.crud
    def test_update_pet_category(self, client, created_pet):
        """Verify that a pet's category can be updated."""
        updated = created_pet.copy()
        updated["category"] = {"id": 2, "name": "Cats"}
        response = client.update_pet(updated)

        assert_status_code(response, 200)
        assert response.json()["category"]["name"] == "Cats"

    @pytest.mark.positive
    @pytest.mark.crud
    def test_update_pet_tags(self, client, created_pet):
        """Verify that a pet's tags can be updated."""
        updated = created_pet.copy()
        updated["tags"] = [{"id": 10, "name": "updated-tag"}]
        response = client.update_pet(updated)

        assert_status_code(response, 200)
        assert response.json()["tags"][0]["name"] == "updated-tag"

    @pytest.mark.positive
    @pytest.mark.crud
    def test_update_pet_photo_urls(self, client, created_pet):
        """Verify that a pet's photoUrls can be updated."""
        updated = created_pet.copy()
        updated["photoUrls"] = ["https://example.com/new-photo.jpg"]
        response = client.update_pet(updated)

        assert_status_code(response, 200)
        assert response.json()["photoUrls"] == ["https://example.com/new-photo.jpg"]

    @pytest.mark.positive
    @pytest.mark.crud
    def test_update_pet_verify_persistence(self, client, created_pet):
        """Verify that updates persist when fetching the pet again."""
        updated = created_pet.copy()
        updated["name"] = "PersistentName"
        client.update_pet(updated)

        response = client.get_pet(created_pet["id"])
        assert_status_code(response, 200)
        assert response.json()["name"] == "PersistentName"

    @pytest.mark.positive
    @pytest.mark.crud
    def test_update_multiple_fields(self, client, created_pet):
        """Verify that multiple fields can be updated at once."""
        updated = created_pet.copy()
        updated["name"] = "MultiUpdate"
        updated["status"] = "pending"
        updated["category"] = {"id": 3, "name": "Birds"}
        response = client.update_pet(updated)

        assert_status_code(response, 200)
        data = response.json()
        assert data["name"] == "MultiUpdate"
        assert data["status"] == "pending"
        assert data["category"]["name"] == "Birds"


class TestUpdatePetPutNegative:
    """Negative scenarios for updating a pet via PUT /pet."""

    @pytest.mark.negative
    @pytest.mark.crud
    def test_update_pet_with_empty_body(self, client):
        """Verify error when sending an empty body."""
        response = client.raw_request(
            "PUT", "/pet", data="",
            headers={"Content-Type": "application/json"},
        )
        assert_status_code(response, (400, 405, 500))

    @pytest.mark.negative
    @pytest.mark.crud
    def test_update_pet_with_invalid_json(self, client):
        """Verify error when sending malformed JSON."""
        response = client.raw_request(
            "PUT", "/pet", data="{invalid json",
            headers={"Content-Type": "application/json"},
        )
        assert_status_code(response, (400, 405, 500))

    @pytest.mark.negative
    @pytest.mark.crud
    def test_update_pet_with_string_id(self, client, created_pet):
        """Verify error when ID is a string."""
        updated = created_pet.copy()
        updated["id"] = "not_a_number"
        response = client.update_pet(updated)

        assert_status_code(response, (400, 405, 500))

    @pytest.mark.negative
    @pytest.mark.crud
    def test_update_pet_without_id(self, client):
        """Verify behavior when updating without specifying an ID."""
        payload = {
            "name": "NoIdPet",
            "photoUrls": ["https://example.com/photo.jpg"],
            "status": "available",
        }
        response = client.update_pet(payload)

        assert_status_code(response, (200, 400, 404, 405))
        if response.status_code == 200:
            pet_id = response.json().get("id")
            if pet_id:
                client.delete_pet(pet_id)


class TestUpdatePetFormPositive:
    """Positive scenarios for updating a pet via POST /pet/{petId} (form data)."""

    @pytest.mark.positive
    @pytest.mark.crud
    def test_update_pet_name_via_form(self, client, created_pet):
        """Verify pet name can be updated via form data."""
        response = client.update_pet_form(
            created_pet["id"],
            {"name": "FormUpdatedName", "status": "available"},
        )
        assert_status_code(response, 200)

        get_response = client.get_pet(created_pet["id"])
        assert get_response.json()["name"] == "FormUpdatedName"

    @pytest.mark.positive
    @pytest.mark.crud
    def test_update_pet_status_via_form(self, client, created_pet):
        """Verify pet status can be updated via form data."""
        response = client.update_pet_form(
            created_pet["id"],
            {"name": created_pet["name"], "status": "sold"},
        )
        assert_status_code(response, 200)

        get_response = client.get_pet(created_pet["id"])
        assert get_response.json()["status"] == "sold"


class TestUpdatePetFormNegative:
    """Negative scenarios for updating a pet via POST /pet/{petId} (form data)."""

    @pytest.mark.negative
    @pytest.mark.crud
    def test_update_nonexistent_pet_via_form(self, client):
        """Verify error when updating a non-existent pet via form."""
        response = client.update_pet_form(
            999999999, {"name": "Ghost", "status": "available"},
        )
        assert_status_code(response, (404, 405))

    @pytest.mark.negative
    @pytest.mark.crud
    def test_update_pet_with_invalid_id_via_form(self, client):
        """Verify error when using invalid ID in form update."""
        response = client.update_pet_form(
            "invalid_id", {"name": "Test", "status": "available"},
        )
        assert_status_code(response, (400, 404, 405))
