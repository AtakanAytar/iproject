"""Tests for GET /pet/{petId} and GET /pet/findByStatus - Read operations."""
import pytest

from helpers.assertions import assert_status_code, assert_json_content_type


class TestGetPetByIdPositive:
    """Positive scenarios for retrieving a pet by ID."""

    @pytest.mark.positive
    @pytest.mark.crud
    def test_get_existing_pet_by_id(self, client, created_pet):
        """Verify that an existing pet can be retrieved by its ID."""
        response = client.get_pet(created_pet["id"])

        assert_status_code(response, 200)
        data = response.json()
        assert data["id"] == created_pet["id"]
        assert data["name"] == created_pet["name"]

    @pytest.mark.positive
    @pytest.mark.crud
    def test_get_pet_returns_all_fields(self, client, created_pet):
        """Verify that GET returns all fields that were set during creation."""
        response = client.get_pet(created_pet["id"])

        assert_status_code(response, 200)
        data = response.json()
        for field in ("id", "name", "photoUrls", "status", "category", "tags"):
            assert field in data, f"Missing field: {field}"

    @pytest.mark.positive
    @pytest.mark.crud
    def test_get_pet_response_content_type(self, client, created_pet):
        """Verify the response Content-Type is application/json."""
        response = client.get_pet(created_pet["id"])

        assert_status_code(response, 200)
        assert_json_content_type(response)


class TestGetPetByIdNegative:
    """Negative scenarios for retrieving a pet by ID."""

    @pytest.mark.negative
    @pytest.mark.crud
    def test_get_pet_with_nonexistent_id(self, client):
        """Verify 404 is returned for a non-existent pet ID."""
        response = client.get_pet(999999999)
        assert_status_code(response, 404)

    @pytest.mark.negative
    @pytest.mark.crud
    @pytest.mark.parametrize("invalid_id", ["invalid_id", "@!#$"])
    def test_get_pet_with_non_numeric_id(self, client, invalid_id):
        """Verify error is returned for non-numeric IDs."""
        response = client.get_pet(invalid_id)
        assert_status_code(response, (400, 404, 405))

    @pytest.mark.negative
    @pytest.mark.crud
    @pytest.mark.parametrize("edge_id", [-1, 0, 99999999999999999])
    def test_get_pet_with_edge_case_id(self, client, edge_id):
        """Verify appropriate error for edge-case IDs (negative, zero, huge)."""
        response = client.get_pet(edge_id)
        assert_status_code(response, (400, 404))


class TestFindPetByStatusPositive:
    """Positive scenarios for finding pets by status."""

    @pytest.mark.positive
    @pytest.mark.crud
    @pytest.mark.parametrize("status", ["available", "pending", "sold"])
    def test_find_pets_by_single_status(self, client, status):
        """Verify pets can be retrieved for each valid status."""
        response = client.find_pets_by_status(status)

        assert_status_code(response, 200)
        data = response.json()
        assert isinstance(data, list)
        if data:
            assert all(pet.get("status") == status for pet in data[:10])

    @pytest.mark.positive
    @pytest.mark.crud
    def test_find_pets_by_multiple_statuses(self, client):
        """Verify pets can be found with multiple status values."""
        response = client.find_pets_by_status(["available", "pending"])

        assert_status_code(response, 200)
        assert isinstance(response.json(), list)

    @pytest.mark.positive
    @pytest.mark.crud
    def test_find_pets_returns_created_pet(self, client, created_pet):
        """Verify that a newly created pet appears in findByStatus results."""
        response = client.find_pets_by_status(created_pet["status"])

        assert_status_code(response, 200)
        pet_ids = [pet["id"] for pet in response.json()]
        assert created_pet["id"] in pet_ids


class TestFindPetByStatusNegative:
    """Negative scenarios for finding pets by status."""

    @pytest.mark.negative
    @pytest.mark.crud
    def test_find_pets_with_invalid_status(self, client):
        """Verify behavior with an invalid status value."""
        response = client.find_pets_by_status("nonexistent")

        if response.status_code == 200:
            assert response.json() == []
        else:
            assert_status_code(response, 400)

    @pytest.mark.negative
    @pytest.mark.crud
    def test_find_pets_without_status_param(self, client):
        """Verify behavior when status parameter is missing."""
        response = client.find_pets_by_status(None)

        assert_status_code(response, (200, 400))
        if response.status_code == 200:
            assert isinstance(response.json(), list)

    @pytest.mark.negative
    @pytest.mark.crud
    def test_find_pets_with_empty_status(self, client):
        """Verify behavior when status parameter is empty."""
        response = client.find_pets_by_status("")

        assert_status_code(response, (200, 400))
