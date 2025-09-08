import json
import os
from src.exporter import DataExporter


def test_export_customers_creates_file(tmp_path):
    exporter = DataExporter()
    customers = [
        {
            "customer_id": 1,
            "full_name": "Alice",
            "email_domain": "example.com",
            "engagement_level": "high",
            "activity_status": "active",
            "acquisition_channel": "website",
            "market_segment": "US-West",
            "customer_tier": "premium",
            "data_quality_score": 95,
        }
    ]
    file_path = tmp_path / "output.json"
    exporter.export_customers(customers, str(file_path))

    assert file_path.exists()
    data = json.loads(file_path.read_text())
    assert "metadata" in data
    assert "customers" in data
    assert data["metadata"]["total_customers"] == 1


def test_generate_summary_report_counts():
    exporter = DataExporter()
    customers = [
        {
            "customer_id": 1,
            "full_name": "Alice",
            "email_domain": "example.com",
            "engagement_level": "high",
            "activity_status": "active",
            "acquisition_channel": "website",
            "market_segment": "US-West",
            "customer_tier": "premium",
            "data_quality_score": 95,
        },
        {
            "customer_id": 2,
            "full_name": "Bob",
            "email_domain": "example.com",
            "engagement_level": "low",
            "activity_status": "inactive",
            "acquisition_channel": "email_campaign",
            "market_segment": "EU-Central",
            "customer_tier": "basic",
            "data_quality_score": 65,
        },
    ]
    summary = exporter.generate_summary_report(customers)
    assert summary["total_customers"] == 2
    assert summary["data_quality_summary"]["high_quality"] == 1
    assert summary["data_quality_summary"]["low_quality"] == 1
