from datetime import date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base, CostRecord
from app.optimizer import generate_recommendations


def test_generate_recommendations_for_untagged_and_underutilized():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()

    record = CostRecord(
        subscription_id="sub-001",
        resource_id="res-vm-003",
        resource_name="idle-vm",
        service_name="Virtual Machine",
        meter_category="Compute",
        region="eastus",
        cost=80.0,
        usage_quantity=15,
        usage_date=date(2026, 6, 2),
        tags=None,
        provisioning_state="Running",
        sku="Standard_D2s_v3",
        utilization=5.0,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    recommendations = generate_recommendations(db)
    assert any(rec.finding == "Untagged resource" for rec in recommendations)
    assert any(rec.finding == "Idle or underutilized resource" for rec in recommendations)
    db.close()
