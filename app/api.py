import json
import os
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db import get_db, init_db
from app.ingest import load_sample_costs
from app.optimizer import refresh_recommendations
from app.models import CostRecord, RemediationRecommendation, Resource
from app.schemas import CostRecordResponse, RemediationRecommendationResponse, RemediationActionRequest
from app.services.ingest_service import ingest_billing_file, ingest_inventory_json

router = APIRouter(prefix="/api/v1")
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE_FILE = os.path.join(BASE_DIR, "sample_data", "azure_costs.json")


@router.post("/ingest", response_model=list[CostRecordResponse])
def ingest_costs(db: Session = Depends(get_db)):
    init_db()
    try:
        records = load_sample_costs(db, SAMPLE_FILE)
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="Sample cost file not found.")
    return records


@router.get("/costs", response_model=list[CostRecordResponse])
def list_costs(db: Session = Depends(get_db)):
    records = db.query(CostRecord).order_by(CostRecord.usage_date.desc()).all()
    return records


@router.get("/recommendations", response_model=list[RemediationRecommendationResponse])
def list_recommendations(db: Session = Depends(get_db)):
    init_db()
    recommendations = refresh_recommendations(db)
    return recommendations


@router.post("/remediation/execute")
def execute_remediation(request: RemediationActionRequest, db: Session = Depends(get_db)):
    recommendation = db.query(RemediationRecommendation).filter(RemediationRecommendation.id == request.recommendation_id).first()
    if not recommendation:
        raise HTTPException(status_code=404, detail="Recommendation not found.")

    recommendation.status = "applied"
    recommendation.action = request.action
    db.add(recommendation)
    db.commit()
    db.refresh(recommendation)
    return {"status": "applied", "recommendation_id": recommendation.id}


@router.get("/recommendations/{recommendation_id}", response_model=RemediationRecommendationResponse)
def get_recommendation(recommendation_id: int, db: Session = Depends(get_db)):
    recommendation = db.query(RemediationRecommendation).filter(RemediationRecommendation.id == recommendation_id).first()
    if not recommendation:
        raise HTTPException(status_code=404, detail="Recommendation not found.")
    return recommendation


@router.post('/upload')
def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    init_db()
    content = file.file.read()
    name = file.filename or 'uploaded'
    if name.lower().endswith('.csv'):
        created = ingest_billing_file(db, content, name)
        return {"created_cost_records": created}
    if name.lower().endswith('.json'):
        payload = content.decode('utf-8')
        try:
            parsed = json.loads(payload)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail='Invalid JSON payload')

        if isinstance(parsed, dict) and "costs" in parsed:
            created = ingest_billing_file(db, content, name)
            return {"created_cost_records": created}
        created_res = ingest_inventory_json(db, payload)
        return {"created_resources": created_res}
    raise HTTPException(status_code=400, detail='Unsupported file type')


@router.post('/analyze')
def analyze(db: Session = Depends(get_db)):
    init_db()
    recs = refresh_recommendations(db)
    return {"recommendations": [r.id for r in recs], "count": len(recs)}


@router.get('/findings', response_model=list[RemediationRecommendationResponse])
def get_findings(db: Session = Depends(get_db)):
    init_db()
    items = db.query(RemediationRecommendation).all()
    return items


@router.get('/dashboard/summary')
def dashboard_summary(db: Session = Depends(get_db)):
    init_db()
    total_resources = db.query(Resource).count()
    total_findings = db.query(RemediationRecommendation).count()
    total_savings = db.query(func.coalesce(func.sum(RemediationRecommendation.estimated_savings), 0.0)).scalar()
    return {
        "total_resources": total_resources,
        "total_findings": total_findings,
        "estimated_monthly_savings": float(total_savings or 0.0),
    }
