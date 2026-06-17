from datetime import date
from typing import Optional
from pydantic import BaseModel
from pydantic import ConfigDict


class CostRecordCreate(BaseModel):
    subscription_id: str
    resource_id: str
    resource_name: str
    service_name: str
    meter_category: str
    region: str
    cost: float
    usage_quantity: float
    usage_date: date
    tags: Optional[str] = None
    provisioning_state: Optional[str] = None
    sku: Optional[str] = None
    utilization: Optional[float] = None


class CostRecordResponse(CostRecordCreate):
    id: int
    model_config = ConfigDict(from_attributes=True)


class RemediationRecommendationResponse(BaseModel):
    id: int
    cost_record_id: Optional[int]
    finding: str
    action: str
    estimated_savings: float
    priority: str
    status: str
    details: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class RemediationActionRequest(BaseModel):
    recommendation_id: int
    action: str
