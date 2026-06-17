import json
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from app.models import Resource, CostRecord, RemediationRecommendation
from app.providers.base import ProviderAdapter


def _parse_properties(props: Any) -> Dict[str, Any]:
    if not props:
        return {}
    if isinstance(props, str):
        try:
            return json.loads(props)
        except json.JSONDecodeError:
            return {"raw": props}
    if isinstance(props, dict):
        return props
    return {}


def _resource_group_from_id(resource_id: Optional[str]) -> Optional[str]:
    if not resource_id:
        return None
    parts = resource_id.split("/")
    if "resourceGroups" in parts:
        idx = parts.index("resourceGroups")
        if idx + 1 < len(parts):
            return parts[idx + 1]
    return None


def rule_unattached_managed_disks(db: Session, provider: ProviderAdapter) -> List[RemediationRecommendation]:
    recs = []
    disks = db.query(Resource).filter(Resource.provider == provider.provider_name, Resource.resource_type.ilike("%disk%"))
    for d in disks:
        props = _parse_properties(d.properties)
        if props.get("managedBy"):
            continue
        savings = 12.0
        cmd = provider.disk_delete_command(d.name or "<disk>", d.resource_group or _resource_group_from_id(d.resource_id) or "<rg>")
        rec = RemediationRecommendation(
            resource_id=d.resource_id,
            finding="Unattached Managed Disk",
            action="Delete unattached managed disk",
            remediation_command=cmd,
            estimated_savings=round(savings, 2),
            priority="high",
            status="pending",
            details=f"Disk {d.name} in {d.resource_group} appears unattached.",
        )
        recs.append(rec)
    return recs


def rule_idle_vms(db: Session, provider: ProviderAdapter, cpu_threshold: float = 5.0) -> List[RemediationRecommendation]:
    recs = []
    vms = db.query(Resource).filter(Resource.provider == provider.provider_name, Resource.resource_type.ilike("%virtualMachines%") | Resource.resource_type.ilike("%vm%"))
    for vm in vms:
        # try to find utilization via linked cost records
        costrec = db.query(CostRecord).filter(CostRecord.resource_id == vm.resource_id).order_by(CostRecord.usage_date.desc()).first()
        util = costrec.utilization if costrec and costrec.utilization is not None else None
        if util is not None and util < cpu_threshold:
            cmd = provider.vm_stop_command(vm.name or "<vm>", vm.resource_group or _resource_group_from_id(vm.resource_id) or "<rg>")
            savings = min((costrec.cost if costrec else 0.0) * 0.5, 100.0)
            rec = RemediationRecommendation(
                resource_id=vm.resource_id,
                finding="Idle VM",
                action="Stop idle VM",
                remediation_command=cmd,
                estimated_savings=savings,
                priority="medium",
                status="pending",
                details=f"VM {vm.name} shows low utilization ({util}%).",
            )
            recs.append(rec)
    return recs


def rule_unused_public_ips(db: Session, provider: ProviderAdapter) -> List[RemediationRecommendation]:
    recs = []
    ips = db.query(Resource).filter(Resource.provider == provider.provider_name, Resource.resource_type.ilike("%publicip%") | Resource.resource_type.ilike("%publicIp%") | Resource.resource_type.ilike("%public-ip%"))
    for ip in ips:
        props = _parse_properties(ip.properties)
        if props.get("ipConfiguration") or props.get("associatedTo"):
            continue
        cmd = provider.public_ip_delete_command(ip.name or "<ip>", ip.resource_group or _resource_group_from_id(ip.resource_id) or "<rg>")
        rec = RemediationRecommendation(
            resource_id=ip.resource_id,
            finding="Unused Public IP",
            action="Delete unused public IP",
            remediation_command=cmd,
            estimated_savings=5.0,
            priority="medium",
            status="pending",
            details=f"Public IP {ip.name} appears unassociated.",
        )
        recs.append(rec)
    return recs
