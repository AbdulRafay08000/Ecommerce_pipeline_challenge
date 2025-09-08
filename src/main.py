# src/main.py
from src.api_client import CustomerAPIClient
from src.data_processor import CustomerDataProcessor
from src.exporter import DataExporter


def main():
    api_client = CustomerAPIClient(base_url="https://reqres.in/api")
    raw_customers = api_client.fetch_all_customers()

    processor = CustomerDataProcessor()
    processed_customers = processor.process_customers(raw_customers)

    exporter = DataExporter()
    exporter.export_customers(processed_customers, "sample_output.json")
    report = exporter.generate_summary_report(processed_customers)

    print("Summary Report:", report)


if __name__ == "__main__":
    main()
