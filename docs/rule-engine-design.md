# Rule Engine Design

Goals
- Modular, testable rule engine where each rule is a small function/class that inspects resources and cost/usage data and emits zero-or-more recommendations.

Architecture
- Rule Registry: a registry mapping `rule_id` -> `Rule` class.
- Rule interface:
  - analyze(resources: Iterable[Resource], costs: Iterable[CostRecord], context: AnalysisContext) -> Iterable[Recommendation]

Rule Lifecycle
1. Load recent data (configurable window, e.g., 30/90 days).
2. Instantiate AnalysisContext (thresholds, provider-specific helpers).
3. Execute rules in the registry in sequence or parallel.
4. Deduplicate and persist recommendations.

Example Rules (Azure-focused)
- Unattached Managed Disk
  - Input: resources where resource_type == Microsoft.Compute/disks and `properties` show `managedBy` is null.
  - Output: recommendation with `estimated_monthly_savings` = disk_size_gb * price_per_gb_month (configurable), remediation_command: `az disk delete --name <disk> --resource-group <rg>`.

- Idle VM
  - Input: compute VMs with low CPU utilization (e.g., avg < 5% over last 7 days) OR no network ingress during period.
  - Suggest stop (`az vm stop`) or resize (`az vm resize --size Standard_DS1_v2`) with estimated savings based on SKU hourly price.

- Unattached Public IP
  - Input: public IPs not associated with NIC or load balancer.
  - Output: `az network public-ip delete --name <name> --resource-group <rg>`.

Remediation Command Generation
- Use provider adapter to assemble CLI templates with resource identifiers.
- Do NOT auto-execute commands by default; surface to operator via API/UI with `dry_run=true`.

Testing
- Unit test each rule with synthetic `Resource` + `CostRecord` fixtures.
- Integration tests run the full pipeline on sample data and assert expected recommendations.
