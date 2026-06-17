# Development Roadmap

Phase 0 — MVP (current)
- FastAPI backend with ingestion endpoints and rule engine.
- SQLite storage and SQLAlchemy models.
- Streamlit dashboard for ingest and recommendations.
- Unit tests for ingest, rules, and API endpoints.

Phase 1 — Improve Reliability
- Add Alembic migrations and Postgres CI target.
- Add background worker (Celery/RQ) for scheduled analysis.
- Add authentication (JWT/OAuth) and RBAC for remediation execution.

Phase 2 — Multi-Cloud
- Implement provider adapters for AWS and GCP.
- Add cost normalization across clouds and cross-cloud reports.

Phase 3 — Automation & Governance
- Add safe-playbook automation with approval flows.
- Integrate with Azure RBAC and managed identities to perform remediations securely.

Developer Productivity
- Setup pre-commit hooks, linters, and formatters.
- Add GitHub Actions for test matrix (Python versions, SQLite/Postgres).
