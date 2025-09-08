import pytest
from src.data_processor import CustomerDataProcessor


def test_process_customers_transformation():
    processor = CustomerDataProcessor()
    raw = [
        {
            "id": 1,
            "email": "test@example.com",
            "first_name": "John",
            "last_name": "Doe",
            "avatar": "",
        }
    ]
    result = processor.process_customers(raw)
    assert result[0]["customer_id"] == 1
    assert result[0]["email_domain"] == "example.com"
    assert result[0]["full_name"] == "John Doe"
    assert 0 <= result[0]["data_quality_score"] <= 100


def test_missing_email_reduces_quality():
    processor = CustomerDataProcessor()
    raw = [
        {"id": 2, "email": "", "first_name": "Jane", "last_name": "Smith", "avatar": ""}
    ]
    result = processor.process_customers(raw)
    assert result[0]["email_domain"] == "unknown"
    assert result[0]["data_quality_score"] < 100


def test_deduplication_keeps_highest_quality():
    processor = CustomerDataProcessor()
    raw = [
        {
            "id": 3,
            "email": "a@test.com",
            "first_name": "",
            "last_name": "",
            "avatar": "",
        },
        {
            "id": 3,
            "email": "a@test.com",
            "first_name": "Good",
            "last_name": "User",
            "avatar": "",
        },
    ]
    result = processor.process_customers(raw)
    assert len(result) == 1
    assert result[0]["full_name"] == "Good User"
