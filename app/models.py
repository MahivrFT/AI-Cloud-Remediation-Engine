from sqlalchemy import Column, Date, Float, Integer, String, Text, JSON
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Resource(Base):
    __tablename__ = "resources"

    id = Column(Integer, primary_key=True, index=True)
    provider = Column(String, default="azure", index=True)
    subscription_id = Column(String, index=True)
    resource_group = Column(String, index=True)
    resource_id = Column(String, index=True)
    name = Column(String, index=True)
    resource_type = Column(String, index=True)
    properties = Column(Text, nullable=True)
    tags = Column(Text, nullable=True)
    created_at = Column(Date, nullable=True)


class CostRecord(Base):
    __tablename__ = "cost_records"

    id = Column(Integer, primary_key=True, index=True)
    subscription_id = Column(String, index=True)
    resource_id = Column(String, index=True)
    resource_name = Column(String, index=True)
    service_name = Column(String, index=True)
    meter_category = Column(String, index=True)
    region = Column(String, index=True)
    cost = Column(Float, nullable=False)
    usage_quantity = Column(Float, nullable=False)
    usage_date = Column(Date, nullable=False)
    tags = Column(Text, nullable=True)
    provisioning_state = Column(String, nullable=True)
    sku = Column(String, nullable=True)
    utilization = Column(Float, nullable=True)


class RemediationRecommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    cost_record_id = Column(Integer, nullable=True)
    resource_id = Column(String, nullable=True)
    finding = Column(String, nullable=False)
    action = Column(String, nullable=False)
    remediation_command = Column(Text, nullable=True)
    estimated_savings = Column(Float, nullable=False, default=0.0)
    priority = Column(String, nullable=False)
    status = Column(String, default="pending", nullable=False)
    details = Column(Text, nullable=True)
