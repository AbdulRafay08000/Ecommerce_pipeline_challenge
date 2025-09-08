import pytest
import requests
from unittest.mock import patch, MagicMock
from src.api_client import CustomerAPIClient


def test_api_client_includes_api_key_header():
    client = CustomerAPIClient(base_url="https://reqres.in/api")
    with patch("requests.get") as mock_get:
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"page": 1, "total_pages": 1, "data": []}
        mock_get.return_value = mock_response

        client._fetch_page(1)

        args, kwargs = mock_get.call_args
        assert "x-api-key" in kwargs["headers"]
        assert kwargs["headers"]["x-api-key"] == "reqres-free-v1"


def test_api_client_retry_on_failure():
    client = CustomerAPIClient(base_url="https://reqres.in/api")

    with patch("requests.get", side_effect=requests.RequestException("Network down")):
        with pytest.raises(Exception) as excinfo:
            client._fetch_page(1)
        assert "Failed to fetch page" in str(excinfo.value)


def test_fetch_all_customers_pagination(monkeypatch):
    client = CustomerAPIClient(base_url="https://reqres.in/api")

    # Mock two pages of data
    def mock_fetch_page(page):
        if page == 1:
            return {
                "page": 1,
                "per_page": 1,
                "total": 2,
                "total_pages": 2,
                "data": [
                    {
                        "id": 1,
                        "email": "a@test.com",
                        "first_name": "A",
                        "last_name": "User",
                        "avatar": "",
                    }
                ],
            }
        else:
            return {
                "page": 2,
                "per_page": 1,
                "total": 2,
                "total_pages": 2,
                "data": [
                    {
                        "id": 2,
                        "email": "b@test.com",
                        "first_name": "B",
                        "last_name": "User",
                        "avatar": "",
                    }
                ],
            }

    monkeypatch.setattr(client, "_fetch_page", mock_fetch_page)

    customers = client.fetch_all_customers()
    assert len(customers) == 2
    assert customers[0]["id"] == 1
    assert customers[1]["id"] == 2
