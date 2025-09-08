# src/exporter.py
import json
from datetime import datetime
from typing import List, Dict
import logging
from .models import (
    CustomerExport,
    ExportMetadata,
    DataQualitySummary,
    ProcessedCustomer,
)

logger = logging.getLogger(__name__)


class DataExporter:
    def export_customers(self, customers: List[Dict], output_file: str):
        # Sort customers by full_name
        customers_sorted = sorted(customers, key=lambda x: x["full_name"])

        # Data quality summary
        quality_summary = DataQualitySummary(
            high_quality=0, medium_quality=0, low_quality=0
        )

        for c in customers_sorted:
            score = c["data_quality_score"]
            if score >= 90:
                quality_summary.high_quality += 1
            elif score >= 70:
                quality_summary.medium_quality += 1
            else:
                quality_summary.low_quality += 1

        # Create metadata with Pydantic model
        metadata = ExportMetadata(
            total_customers=len(customers_sorted),
            export_timestamp=datetime.utcnow().isoformat() + "Z",
            data_quality_summary=quality_summary.dict(),
        )

        # Create full export with Pydantic model
        export_data = {"metadata": metadata.dict(), "customers": customers_sorted}

        with open(output_file, "w") as f:
            json.dump(export_data, f, indent=4)
        logger.info(f"Exported {len(customers_sorted)} customers to {output_file}")

    def generate_summary_report(self, customers: List[Dict]) -> Dict:
        quality_summary = {"high_quality": 0, "medium_quality": 0, "low_quality": 0}
        for c in customers:
            score = c["data_quality_score"]
            if score >= 90:
                quality_summary["high_quality"] += 1
            elif score >= 70:
                quality_summary["medium_quality"] += 1
            else:
                quality_summary["low_quality"] += 1
        return {
            "total_customers": len(customers),
            "data_quality_summary": quality_summary,
        }
