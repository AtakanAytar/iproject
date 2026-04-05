"""Tests for DELETE /pet/{petId} - Delete operations."""
import pytest

from config.config import Config
from helpers.assertions import assert_status_code, assert_json_content_type


class TestDeletePetPositive:
    """Positive scenarios for deleting a pet."""

    @pytest.mark.positive
    @pytest.mark.crud
    def test_delete_existing_pet(self, client, pet_payload):
        """Verify that an existing pet can be deleted successfully."""
        payload = pet_payload()
        create_resp = client.create_pet(payload)
        assert_status_code(create_resp, 200)
        pet_id = create_resp.json()["id"]

        response = client.delete_pet(pet_id)
        assert_status_code(response, 200)

    @pytest.mark.positive
    @pytest.mark.crud
    def test_delete_pet_is_no_longer_retrievable(self, client, pet_payload):
        """Verify that a deleted pet returns 404 on subsequent GET."""
        payload = pet_payload()
        create_resp = client.create_pet(payload)
        assert_status_code(create_resp, 200)
        pet_id = create_resp.json()["id"]

        client.delete_pet(pet_id)

        get_resp = client.get_pet(pet_id)
        assert_status_code(get_resp, 404)

    @pytest.mark.positive
    @pytest.mark.crud
    def test_delete_pet_with_api_key_header(self, client, pet_payload):
        """Verify that delete works when api_key header is provided."""
        payload = pet_payload()
        create_resp = client.create_pet(payload)
        assert_status_code(create_resp, 200)
        pet_id = create_resp.json()["id"]

        response = client.delete_pet(pet_id, api_key=Config.API_KEY)
        assert_status_code(response, 200)

    @pytest.mark.positive
    @pytest.mark.crud
    def test_delete_pet_response_content_type(self, client, pet_payload):
        """Verify the response Content-Type after deletion."""
        payload = pet_payload()
        create_resp = client.create_pet(payload)
        pet_id = create_resp.json()["id"]

        response = client.delete_pet(pet_id)
        assert_status_code(response, 200)
        assert_json_content_type(response)

    @pytest.mark.positive
    @pytest.mark.crud
    def test_delete_pet_not_in_find_by_status(self, client, pet_payload):
        """Verify deleted pet no longer appears in findByStatus results."""
        payload = pet_payload(status="available")
        create_resp = client.create_pet(payload)
        pet_id = create_resp.json()["id"]

        client.delete_pet(pet_id)

        find_resp = client.find_pets_by_status("available")
        if find_resp.status_code == 200:
            pet_ids = [pet["id"] for pet in find_resp.json()]
            assert pet_id not in pet_ids


class TestDeletePetNegative:
    """Negative scenarios for deleting a pet."""

    @pytest.mark.negative
    @pytest.mark.crud
    def test_delete_nonexistent_pet(self, client):
        """Verify appropriate response when deleting a non-existent pet."""
        response = client.delete_pet(999999999)
        assert_status_code(response, 404)

    @pytest.mark.negative
    @pytest.mark.crud
    @pytest.mark.parametrize("invalid_id", ["invalid_id", "!@#$"])
    def test_delete_pet_with_non_numeric_id(self, client, invalid_id):
        """Verify error when using non-numeric IDs for deletion."""
        response = client.delete_pet(invalid_id)
        assert_status_code(response, (400, 404, 405))

    @pytest.mark.negative
    @pytest.mark.crud
    @pytest.mark.parametrize("edge_id", [-1, 0])
    def test_delete_pet_with_edge_case_id(self, client, edge_id):
        """Verify error when using edge-case IDs for deletion."""
        response = client.delete_pet(edge_id)
        assert_status_code(response, (400, 404))

    @pytest.mark.negative
    @pytest.mark.crud
    def test_delete_already_deleted_pet(self, client, pet_payload):
        """Verify that deleting an already-deleted pet returns 404."""
        payload = pet_payload()
        create_resp = client.create_pet(payload)
        pet_id = create_resp.json()["id"]

        client.delete_pet(pet_id)

        response = client.delete_pet(pet_id)
        assert_status_code(response, 404)
