from typing import Optional
from .azure import AzureProvider
from .aws import AWSProvider
from .gcp import GCPProvider


def get_provider(provider_name: Optional[str] = None):
    name = (provider_name or "azure").lower()
    if name == "azure":
        return AzureProvider()
    if name == "aws":
        return AWSProvider()
    if name == "gcp":
        return GCPProvider()
    raise ValueError(f"Unknown provider: {provider_name}")
