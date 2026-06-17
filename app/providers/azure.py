import json
from typing import Any, Dict, List
from .base import ProviderAdapter


class AzureProvider(ProviderAdapter):
    provider_name = "azure"

    def provider_metadata(self) -> dict:
        return {
            "provider_name": self.provider_name,
            "description": "Microsoft Azure cloud provider adapter",
            "supported_resource_types": ["Microsoft.Compute/disks", "Microsoft.Compute/virtualMachines", "Microsoft.Network/publicIPAddresses"],
        }

    def normalize_inventory_item(self, item: dict) -> dict:
        resource_id = item.get("id") or item.get("resourceId") or item.get("resource_id")
        name = item.get("name") or item.get("properties", {}).get("name")
        rg = None
        if resource_id:
            parts = resource_id.split("/")
            if "resourceGroups" in parts:
                try:
                    rg = parts[parts.index("resourceGroups") + 1]
                except Exception:
                    rg = None

        return {
            "provider": self.provider_name,
            "resource_id": resource_id,
            "name": name or item.get("name"),
            "resource_group": rg,
            "resource_type": item.get("type") or item.get("resourceType"),
            "properties": item.get("properties") or item,
            "tags": item.get("tags"),
        }

    def parse_inventory(self, payload: Any) -> List[Dict[str, Any]]:
        # Expect JSON array of resources or Azure ARM export format with "value"
        if isinstance(payload, str):
            payload = json.loads(payload)

        if isinstance(payload, dict) and "value" in payload:
            items = payload.get("value", [])
        elif isinstance(payload, list):
            items = payload
        else:
            items = []

        return [self.normalize_inventory_item(item) for item in items]

    def disk_delete_command(self, disk_name: str, resource_group: str) -> str:
        return f"az disk delete --name {disk_name} --resource-group {resource_group} --yes"

    def vm_stop_command(self, vm_name: str, resource_group: str) -> str:
        return f"az vm stop --name {vm_name} --resource-group {resource_group}"

    def public_ip_delete_command(self, ip_name: str, resource_group: str) -> str:
        return f"az network public-ip delete --name {ip_name} --resource-group {resource_group}"
