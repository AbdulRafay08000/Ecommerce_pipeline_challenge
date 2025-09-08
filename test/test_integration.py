import pytest
from src.api_client import CustomerAPIClient
from src.data_processor import CustomerDataProcessor
from src.exporter import DataExporter


def test_full_pipeline(monkeypatch, tmp_path):
    # Mock API
    client = CustomerAPIClient(base_url="https://reqres.in/api")

    def mock_fetch_page(page):
        return {
            "page": 1,
            "per_page": 1,
            "total": 1,
            "total_pages": 1,
            "data": [
                {
                    "id": 1,
                    "email": "john.doe@test.com",
                    "first_name": "John",
                    "last_name": "Doe",
                    "avatar": "",
                }
            ],
        }

    monkeypatch.setattr(client, "_fetch_page", mock_fetch_page)

    # Pipeline
    raw = client.fetch_all_customers()
    processed = CustomerDataProcessor().process_customers(raw)
    output_file = tmp_path / "out.json"
    DataExporter().export_customers(processed, str(output_file))

    assert output_file.exists()
