import json
from datetime import datetime
from typing import List
from sqlalchemy.orm import Session
from app.models import CostRecord
from app.schemas import CostRecordCreate


def parse_tags(tags):
    if isinstance(tags, dict):
        return json.dumps(tags)
    return tags if tags is not None else None


def load_sample_costs(db: Session, sample_file: str) -> List[CostRecord]:
    with open(sample_file, "r", encoding="utf-8") as fh:
        payload = json.load(fh)

    records = []
    for item in payload.get("costs", []):
        record_data = CostRecordCreate(
            subscription_id=item.get("subscription_id", "unknown"),
            resource_id=item.get("resource_id", "unknown"),
            resource_name=item.get("resource_name", "unknown"),
            service_name=item.get("service_name", "unknown"),
            meter_category=item.get("meter_category", "unknown"),
            region=item.get("region", "unknown"),
            cost=float(item.get("cost", 0.0)),
            usage_quantity=float(item.get("usage_quantity", 0.0)),
            usage_date=datetime.strptime(item.get("usage_date"), "%Y-%m-%d").date(),
            tags=parse_tags(item.get("tags")),
            provisioning_state=item.get("provisioning_state"),
            sku=item.get("sku"),
            utilization=float(item.get("utilization")) if item.get("utilization") is not None else None,
        )

        record = CostRecord(**record_data.dict())
        db.add(record)
        records.append(record)

    db.commit()
    for record in records:
        db.refresh(record)

    return records
