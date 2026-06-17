from typing import List
from sqlalchemy.orm import Session
from app.models import Resource, CostRecord, RemediationRecommendation
from app.providers.azure import AzureProvider


def rule_unattached_managed_disks(db: Session, provider: AzureProvider) -> List[RemediationRecommendation]:
    recs = []
    # disks resource type often contains 'disk'
    disks = db.query(Resource).filter(Resource.resource_type.ilike("%disk%")).all()
    for d in disks:
        props = d.properties or ""
        if "managedBy" in (props or ""):
            # skip attached
            continue
        # estimate savings: simplistic stub, e.g., $5/mo per 10GB
        savings = 10.0
        cmd = provider.disk_delete_command(d.name or "<disk>", d.resource_group or "<rg>")
        rec = RemediationRecommendation(
            resource_id=d.resource_id,
            finding="Unattached Managed Disk",
            action="Delete unattached managed disk",
            remediation_command=cmd,
            estimated_savings=savings,
            priority="high",
            status="pending",
            details=f"Disk {d.name} in {d.resource_group} appears unattached.",
        )
        recs.append(rec)
    return recs


def rule_idle_vms(db: Session, provider: AzureProvider, cpu_threshold: float = 5.0) -> List[RemediationRecommendation]:
    recs = []
    vms = db.query(Resource).filter(Resource.resource_type.ilike("%virtualMachines%") | Resource.resource_type.ilike("%vm%"))
    for vm in vms:
        # try to find utilization via linked cost records
        costrec = db.query(CostRecord).filter(CostRecord.resource_id == vm.resource_id).order_by(CostRecord.usage_date.desc()).first()
        util = costrec.utilization if costrec and costrec.utilization is not None else None
        if util is not None and util < cpu_threshold:
            cmd = provider.vm_stop_command(vm.name or "<vm>", vm.resource_group or "<rg>")
            savings = 50.0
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


def rule_unused_public_ips(db: Session, provider: AzureProvider) -> List[RemediationRecommendation]:
    recs = []
    ips = db.query(Resource).filter(Resource.resource_type.ilike("%publicip%") | Resource.resource_type.ilike("%publicIp%") | Resource.resource_type.ilike("%public-ip%"))
    for ip in ips:
        # check properties for association
        props = ip.properties or ""
        if "ipConfiguration" in (props or "") or "associatedTo" in (props or ""):
            continue
        cmd = provider.public_ip_delete_command(ip.name or "<ip>", ip.resource_group or "<rg>")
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
