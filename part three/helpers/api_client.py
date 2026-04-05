import logging
import requests

from config.config import Config

logger = logging.getLogger(__name__)


class PetStoreClient:
    """Reusable HTTP client for the Petstore API."""

    def __init__(self, base_url=None, timeout=None):
        self.base_url = base_url or Config.BASE_URL
        self.timeout = timeout or Config.REQUEST_TIMEOUT
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})

    def create_pet(self, payload):
        """POST /pet"""
        url = f"{self.base_url}/pet"
        logger.info("POST %s | payload=%s", url, payload)
        response = self.session.post(url, json=payload, timeout=self.timeout)
        logger.info("Response %s: %s", response.status_code, response.text[:200])
        return response

    def get_pet(self, pet_id):
        """GET /pet/{petId}"""
        url = f"{self.base_url}/pet/{pet_id}"
        logger.info("GET %s", url)
        response = self.session.get(url, timeout=self.timeout)
        logger.info("Response %s: %s", response.status_code, response.text[:200])
        return response

    def find_pets_by_status(self, status):
        """GET /pet/findByStatus"""
        url = f"{self.base_url}/pet/findByStatus"
        params = {"status": status} if status is not None else {}
        logger.info("GET %s | params=%s", url, params)
        response = self.session.get(url, params=params, timeout=self.timeout)
        logger.info("Response %s: %s...", response.status_code, response.text[:200])
        return response

    def update_pet(self, payload):
        """PUT /pet"""
        url = f"{self.base_url}/pet"
        logger.info("PUT %s | payload=%s", url, payload)
        response = self.session.put(url, json=payload, timeout=self.timeout)
        logger.info("Response %s: %s", response.status_code, response.text[:200])
        return response

    def update_pet_form(self, pet_id, data):
        """POST /pet/{petId} with form data"""
        url = f"{self.base_url}/pet/{pet_id}"
        logger.info("POST (form) %s | data=%s", url, data)
        response = self.session.post(
            url,
            data=data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=self.timeout,
        )
        logger.info("Response %s: %s", response.status_code, response.text[:200])
        return response

    def delete_pet(self, pet_id, api_key=None):
        """DELETE /pet/{petId}"""
        url = f"{self.base_url}/pet/{pet_id}"
        headers = {}
        if api_key:
            headers["api_key"] = api_key
        logger.info("DELETE %s", url)
        response = self.session.delete(url, headers=headers, timeout=self.timeout)
        logger.info("Response %s: %s", response.status_code, response.text[:200])
        return response

    def raw_request(self, method, path, **kwargs):
        """Send a raw request for edge-case / negative tests."""
        url = f"{self.base_url}{path}"
        kwargs.setdefault("timeout", self.timeout)
        logger.info("%s %s | kwargs=%s", method.upper(), url, kwargs)
        response = self.session.request(method, url, **kwargs)
        logger.info("Response %s: %s", response.status_code, response.text[:200])
        return response
