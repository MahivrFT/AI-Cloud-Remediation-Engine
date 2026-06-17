import json
from typing import Any, Dict, List
from .base import ProviderAdapter


class GCPProvider(ProviderAdapter):
    provider_name = "gcp"

    def parse_inventory(self, payload: Any) -> List[Dict[str, Any]]:
        if isinstance(payload, str):
            payload = json.loads(payload)

        if isinstance(payload, dict) and "resources" in payload:
            items = payload["resources"]
        elif isinstance(payload, list):
            items = payload
        else:
            items = []

        return [
            {
                "provider": "gcp",
                "resource_id": item.get("id"),
                "name": item.get("name"),
                "resource_group": item.get("labels", {}).get("resource_group"),
                "resource_type": item.get("type"),
                "properties": item.get("properties") or item,
                "tags": item.get("labels"),
            }
            for item in items
        ]

    def disk_delete_command(self, disk_name: str, resource_group: str) -> str:
        return f"gcloud compute disks delete {disk_name} --zone={resource_group} --quiet"

    def vm_stop_command(self, vm_name: str, resource_group: str) -> str:
        return f"gcloud compute instances stop {vm_name} --zone={resource_group}"

    def public_ip_delete_command(self, ip_name: str, resource_group: str) -> str:
        return f"gcloud compute addresses delete {ip_name} --region={resource_group} --quiet"
