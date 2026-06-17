from typing import List, Optional
from sqlalchemy.orm import Session
from app.models import RemediationRecommendation, CostRecord
from app.providers import get_provider
from app.rules import rule_unattached_managed_disks, rule_idle_vms, rule_unused_public_ips
from app.config import settings


def _priority_for_savings(savings: float) -> str:
    if savings >= 100.0:
        return "high"
    if savings >= 25.0:
        return "medium"
    return "low"


def _build_recommendation_from_record(record: CostRecord, finding: str, action: str, savings: float, details: Optional[str] = None):
    return RemediationRecommendation(
        cost_record_id=record.id,
        resource_id=record.resource_id,
        finding=finding,
        action=action,
        remediation_command=None,
        estimated_savings=round(savings, 2),
        priority=_priority_for_savings(savings),
        status="pending",
        details=details,
    )


def generate_recommendations(db: Session) -> List[RemediationRecommendation]:
    records = db.query(CostRecord).all()
    recommendations: List[RemediationRecommendation] = []

    for record in records:
        if not (record.tags and str(record.tags).strip()):
            recommendations.append(
                _build_recommendation_from_record(
                    record,
                    finding="Untagged resource",
                    action="Add resource tags and classifications",
                    savings=min(record.cost * 0.15, 100.0),
                    details="Tagged resources improve cost visibility and chargeback accuracy.",
                )
            )

        if record.utilization is not None and record.utilization < 10.0 and record.cost > 0:
            recommendations.append(
                _build_recommendation_from_record(
                    record,
                    finding="Idle or underutilized resource",
                    action="Rightsize or deallocate resource",
                    savings=min(record.cost * 0.45, 300.0),
                    details=f"Observed utilization {record.utilization}%. Consider rightsizing or suspending this resource.",
                )
            )

        if record.provisioning_state and record.provisioning_state.lower() in {"stopped", "deallocated"} and record.cost > 0:
            recommendations.append(
                _build_recommendation_from_record(
                    record,
                    finding="Stopped resource still incurring cost",
                    action="Delete or fully deallocate stopped resource",
                    savings=min(record.cost * 0.5, 200.0),
                    details="Stopped Azure VMs or resources may still have associated storage and reserved capacity costs.",
                )
            )

        if record.sku and record.sku.lower().startswith("standard_") and record.service_name.lower().startswith("virtual machine"):
            recommendations.append(
                _build_recommendation_from_record(
                    record,
                    finding="Potential lower-cost VM SKU",
                    action="Evaluate lower-cost VM series",
                    savings=min(record.cost * 0.25, 150.0),
                    details="Standard VM SKUs can often be replaced with burstable or lower-tier options for dev/test workloads.",
                )
            )

        if record.meter_category and "storage" in record.meter_category.lower() and record.usage_quantity > 0:
            recommendations.append(
                _build_recommendation_from_record(
                    record,
                    finding="Storage cost optimization opportunity",
                    action="Move data to a cooler storage tier",
                    savings=min(record.cost * 0.2, 120.0),
                    details="Cold or archive storage can reduce recurring storage charges for infrequently accessed data.",
                )
            )

    return recommendations



def refresh_recommendations(db: Session) -> List[RemediationRecommendation]:
    # Remove existing recommendations before regeneration.
    existing = db.query(RemediationRecommendation).all()
    for item in existing:
        db.delete(item)
    db.commit()

    provider = get_provider(settings.provider_name)
    new_recs = []
    new_recs.extend(rule_unattached_managed_disks(db, provider))
    new_recs.extend(rule_idle_vms(db, provider))
    new_recs.extend(rule_unused_public_ips(db, provider))

    if new_recs:
        db.add_all(new_recs)
        db.commit()
        for r in new_recs:
            db.refresh(r)

    return new_recs
