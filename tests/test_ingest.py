import os
import tempfile
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models import Base, CostRecord
from app.ingest import load_sample_costs


def test_load_sample_costs_creates_records():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()

    sample_file = os.path.join(os.path.dirname(__file__), "..", "sample_data", "azure_costs.json")
    sample_file = os.path.abspath(sample_file)

    records = load_sample_costs(db, sample_file)
    assert len(records) == 5
    assert db.query(CostRecord).count() == 5
    assert records[0].resource_name == "dev-vm-001"
    db.close()
