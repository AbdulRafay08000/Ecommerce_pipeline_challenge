# src/data_processor.py
import random
import logging
from typing import List, Dict
from .models import (
    ProcessedCustomer,
    EngagementLevel,
    ActivityStatus,
    AcquisitionChannel,
    MarketSegment,
    CustomerTier,
)

logger = logging.getLogger(__name__)


class CustomerDataProcessor:
    def process_customers(self, raw_customers: List[Dict]) -> List[Dict]:
        processed = []
        for c in raw_customers:
            data_quality_score = 100
            email_domain = "unknown"

            # Check for email validity
            if "email" in c and c["email"]:
                try:
                    email_domain = c["email"].split("@")[1]
                except IndexError:
                    email_domain = "unknown"
                    data_quality_score -= 20  # Penalize invalid email format
            else:
                data_quality_score -= 20  # Penalize missing email

            # Check for full name
            full_name = f"{c.get('first_name', '')} {c.get('last_name', '')}".strip()
            if not full_name:
                data_quality_score -= 20  # Penalize missing name

            # Check for missing avatar (optional field)
            if not c.get("avatar"):
                data_quality_score -= 10  # Penalize missing avatar

            # Use enums for standardized values
            customer = ProcessedCustomer(
                customer_id=c.get("id"),
                full_name=full_name if full_name else "unknown",
                email_domain=email_domain,
                engagement_level=random.choice(list(EngagementLevel)),
                activity_status=random.choice(list(ActivityStatus)),
                acquisition_channel=random.choice(list(AcquisitionChannel)),
                market_segment=random.choice(list(MarketSegment)),
                customer_tier=random.choice(list(CustomerTier)),
                data_quality_score=max(
                    data_quality_score, 0
                ),  # Ensure score is non-negative
            )
            processed.append(customer.dict())

        # Deduplicate by highest quality score
        deduped = {}
        for c in processed:
            cid = c["customer_id"]
            if (
                cid not in deduped
                or c["data_quality_score"] > deduped[cid]["data_quality_score"]
            ):
                deduped[cid] = c
        return list(deduped.values())
