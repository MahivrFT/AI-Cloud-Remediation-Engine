import json
from typing import Any, Dict, List
from .base import ProviderAdapter


class AWSProvider(ProviderAdapter):
    provider_name = "aws"

    def parse_inventory(self, payload: Any) -> List[Dict[str, Any]]:
        if isinstance(payload, str):
            payload = json.loads(payload)

        if isinstance(payload, dict) and "Resources" in payload:
            items = payload["Resources"]
        elif isinstance(payload, list):
            items = payload
        else:
            items = []

        return [
            {
                "provider": "aws",
                "resource_id": item.get("ResourceId") or item.get("Id"),
                "name": item.get("ResourceName") or item.get("Name"),
                "resource_group": item.get("ResourceGroup"),
                "resource_type": item.get("Type") or item.get("ResourceType"),
                "properties": item.get("Properties") or item,
                "tags": item.get("Tags"),
            }
            for item in items
        ]

    def disk_delete_command(self, disk_name: str, resource_group: str) -> str:
        return f"aws ec2 delete-volume --volume-id {disk_name}"

    def vm_stop_command(self, vm_name: str, resource_group: str) -> str:
        return f"aws ec2 stop-instances --instance-ids {vm_name}"

    def public_ip_delete_command(self, ip_name: str, resource_group: str) -> str:
        return f"aws ec2 release-address --allocation-id {ip_name}"
