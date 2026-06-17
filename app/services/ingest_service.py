import csv
import json
from datetime import datetime
from typing import IO, List
from sqlalchemy.orm import Session
from app.models import Resource, CostRecord
from app.providers import get_provider


def _normalize_value(value):
    if isinstance(value, str):
        value = value.strip()
        return value if value else None
    return value


def _to_json_string(value):
    if isinstance(value, dict):
        return json.dumps(value)
    if value is None:
        return None
    return str(value)


def parse_billing_csv(f: IO) -> List[dict]:
    reader = csv.DictReader(f)
    return [row for row in reader if any(row.values())]


def parse_billing_json(payload: str) -> List[dict]:
    data = json.loads(payload)
    if isinstance(data, dict):
        return data.get("costs", [])
    if isinstance(data, list):
        return data
    return []


def _parse_date(value: str):
    if not value:
        return None
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%Y/%m/%d"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def _validate_cost_record(item: dict) -> bool:
    required_fields = ["subscription_id", "resource_id", "resource_name", "service_name", "meter_category", "region", "cost", "usage_quantity"]
    return all(_normalize_value(item.get(field)) is not None for field in required_fields)


def ingest_billing_file(db: Session, file_bytes: bytes, filename: str) -> int:
    text = file_bytes.decode("utf-8")
    if filename.lower().endswith(".csv"):
        rows = parse_billing_csv(text.splitlines())
    else:
        rows = parse_billing_json(text)

    created = 0
    for item in rows:
        if not _validate_cost_record(item):
            continue

        usage_date = _parse_date(item.get("usage_date")) or datetime.utcnow().date()
        try:
            rec = CostRecord(
                subscription_id=_normalize_value(item.get("subscription_id")) or "",
                resource_id=_normalize_value(item.get("resource_id") or item.get("resourceId") or item.get("id")) or "",
                resource_name=_normalize_value(item.get("resource_name") or item.get("name")) or "",
                service_name=_normalize_value(item.get("service_name") or item.get("service")) or "",
                meter_category=_normalize_value(item.get("meter_category") or item.get("meter")) or "",
                region=_normalize_value(item.get("region")) or "",
                cost=float(item.get("cost") or 0.0),
                usage_quantity=float(item.get("usage_quantity") or 0.0),
                usage_date=usage_date,
                tags=_to_json_string(item.get("tags")),
                provisioning_state=_normalize_value(item.get("provisioning_state")),
                sku=_normalize_value(item.get("sku")),
                utilization=float(item.get("utilization")) if _normalize_value(item.get("utilization")) is not None else None,
            )
            db.add(rec)
            created += 1
        except Exception:
            continue

    db.commit()
    return created


def ingest_inventory_json(db: Session, payload: str, provider_name: str = None) -> int:
    provider = get_provider(provider_name)
    parsed = provider.parse_inventory(payload)
    created = 0

    for item in parsed:
        rid = _normalize_value(item.get("resource_id"))
        if not rid:
            continue

        tags = _to_json_string(item.get("tags"))
        res = Resource(
            provider=provider.provider_name,
            subscription_id=_normalize_value(item.get("subscription_id") or item.get("subscriptionId")) or "",
            resource_group=_normalize_value(item.get("resource_group")),
            resource_id=rid,
            name=_normalize_value(item.get("name")) or "",
            resource_type=_normalize_value(item.get("resource_type")) or "",
            properties=json.dumps(item.get("properties") or {}),
            tags=tags,
        )
        db.add(res)
        created += 1

    db.commit()
    return created
