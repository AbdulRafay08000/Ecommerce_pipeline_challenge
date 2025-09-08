import requests
import time
import logging
from typing import List, Dict
from .models import APIResponse, RawCustomer

# Set up logging for debugging purposes
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CustomerAPIClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")  # Ensure no trailing slash
        self.headers = {"x-api-key": "reqres-free-v1"}  # API key for authentication

    def _fetch_page(self, page_number: int) -> Dict:
        """
        Fetch a single page of customer data from the API.
        Includes retry logic for handling transient errors.
        """
        url = f"{self.base_url}/users?page={page_number}"
        retries = 3
        backoff = 1

        for attempt in range(1, retries + 1):
            try:
                logger.info(f"Attempting to fetch page {page_number} (Try {attempt})")
                response = requests.get(url, headers=self.headers, timeout=5)

                if response.status_code == 429:  # Rate limit hit
                    logger.warning(
                        f"Rate limit encountered. Waiting {backoff}s before retrying..."
                    )
                    time.sleep(backoff)
                    backoff *= 2
                    continue

                response.raise_for_status()  # Raise an error for HTTP issues
                logger.info(f"Successfully fetched page {page_number}")
                return response.json()

            except requests.HTTPError as http_err:
                logger.error(f"HTTP error on page {page_number}: {http_err}")
                time.sleep(backoff)
                backoff *= 2
            except requests.RequestException as req_err:
                logger.error(f"Network error on page {page_number}: {req_err}")
                time.sleep(backoff)
                backoff *= 2

        raise Exception(f"Failed to fetch page {page_number} after {retries} attempts")

    def fetch_all_customers(self) -> List[Dict]:
        """
        Fetch all customer data across multiple pages.
        Handles pagination and deduplication.
        """
        logger.info("Starting to fetch all customer data...")
        all_customers = []
        seen_ids = set()
        page = 1

        while True:
            page_data = self._fetch_page(page)
            api_response = APIResponse(**page_data)  # Validate and parse response

            for customer in api_response.data:
                if customer.id not in seen_ids:  # Avoid duplicates
                    all_customers.append(customer.dict())
                    seen_ids.add(customer.id)

            if page >= api_response.total_pages:
                break

            page += 1

        logger.info(f"Fetched {len(all_customers)} unique customers in total.")
        return all_customers
