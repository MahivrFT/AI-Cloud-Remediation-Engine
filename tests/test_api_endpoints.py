import json
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.models import Base


client = TestClient(app)


def setup_module(module):
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    module.engine = engine
    module.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_analyze_endpoint_returns_payload():
    response = client.post("/api/v1/analyze")
    assert response.status_code == 200
    assert "count" in response.json()


def test_docs_endpoint_is_available():
    response = client.get("/docs")
    assert response.status_code == 200
    assert "Swagger UI" in response.text or "OpenAPI" in response.text


def test_upload_json_inventory_accepts_payload():
    payload = {
        "value": [
            {
                "id": "/subscriptions/sub-001/resourceGroups/rg-dev/providers/Microsoft.Compute/disks/dev-disk-001",
                "name": "dev-disk-001",
                "type": "Microsoft.Compute/disks",
                "properties": {"diskSizeGb": 128},
            }
        ]
    }
    response = client.post(
        "/api/v1/upload",
        files={"file": ("inventory.json", json.dumps(payload), "application/json")},
    )
    assert response.status_code == 200
    assert response.json()["created_resources"] == 1
