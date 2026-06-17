from __future__ import annotations
from typing import Any, Dict


class ProviderAdapter:
    """Abstract provider adapter. Implement provider-specific parsing and CLI templates."""

    provider_name: str = "base"

    def parse_inventory(self, payload: Any) -> Dict[str, Any]:
        raise NotImplementedError()

    def normalize_inventory_item(self, item: dict) -> dict:
        raise NotImplementedError()

    def provider_metadata(self) -> dict:
        return {
            "provider_name": self.provider_name,
            "description": "Generic cloud provider adapter",
        }

    def disk_delete_command(self, disk_name: str, resource_group: str) -> str:
        raise NotImplementedError()

    def vm_stop_command(self, vm_name: str, resource_group: str) -> str:
        raise NotImplementedError()

    def public_ip_delete_command(self, ip_name: str, resource_group: str) -> str:
        raise NotImplementedError()
