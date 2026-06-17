# Cloud Cost Optimizer & Remediation Engine — Architecture

Overview
- Purpose: Azure-first cost optimizer and remediation engine (MVP).
- Stack: Python, FastAPI, SQLAlchemy, SQLite, Streamlit.

High-level Layers
- API Layer: FastAPI application exposing endpoints for ingestion, analysis, recommendations, and remediation actions.
- Business Logic Layer: Services that orchestrate ingestion, normalization, cost analysis, and recommendation lifecycle.
- Rule Engine: Modular rule evaluator that accepts normalized resources and billing data, executes rules, and emits recommendations with remediation commands.
- Data Access Layer: SQLAlchemy ORM models and repository classes for persistence in SQLite.
- Dashboard Layer: Streamlit app that consumes API endpoints to visualize spend and recommendations.

Provider Abstraction
- All cloud-specific logic lives behind a provider adapter interface (e.g., `providers.azure`, `providers.aws`).
- Adapters implement inventory ingestion, CLI command templates, and resource-type mappings.

Data Flow
1. Ingest: CSV/JSON billing exports and inventory uploaded via API or Streamlit UI.
2. Normalize: Ingested files converted to canonical models (Resource, CostRecord).
3. Store: Persist normalized rows in SQLite using repositories.
4. Analyze: Rule Engine processes recent data and generates `RemediationRecommendation` records.
5. Remediate: API exposes remediation commands (Azure CLI) for manual or automated execution.

Security & Ops
- Configuration via environment variables and `.env` with `pydantic-settings`.
- Logging with structured JSON output using `structlog` or `logging` configured for JSON.
- Error handling with FastAPI exception handlers and centralized service-layer exceptions.

Notes for Extensibility
- Add providers by implementing the `ProviderAdapter` interface and registering in the provider factory.
- Swap SQLite for Postgres in production by changing `DATABASE_URL` and running migrations (Alembic).

Repository Folder Structure

```
ai-cloud-remediation-engine/
├─ app/
│  ├─ main.py                # FastAPI app factory and router include
│  ├─ api.py                 # API router endpoints (ingest, costs, recommendations, remediation)
│  ├─ db.py                  # SQLAlchemy engine, SessionLocal, init_db, get_db
│  ├─ models.py              # ORM models: Resource, CostRecord, RemediationRecommendation
│  ├─ repositories/          # Repository classes for DB access (resource_repo, cost_repo, rec_repo)
│  ├─ services/              # Business services (ingest_service, analysis_service, remediation_service)
│  ├─ optimizer/             # Rule engine implementation and rule registry
│  ├─ providers/             # Cloud provider adapters (azure, aws, gcp)
│  └─ utils/                 # Config, logging, helpers
├─ dashboard/                # Streamlit app that calls API
├─ docs/                     # Architecture and design docs
├─ sample_data/              # Example billing & inventory files
├─ tests/                    # Unit and integration tests
├─ data/                     # SQLite database file (data/costs.db)
├─ requirements.txt
└─ prompts.md                # Audit log of prompts
```

Responsibilities by Module
- `app/api.py`: request validation, authentication, exposing operations.
- `app/services/`: orchestrates ingestion normalization, triggers rule engine, composes recommendations.
- `app/optimizer/`: rule implementations, registration, deduplication logic.
- `app/repositories/`: encapsulate SQLAlchemy queries and transactions.
- `app/providers/azure`: Azure-specific parsing, price lookup helpers, CLI template generation.

Data Flow Diagram

```mermaid
flowchart TD
	A[Upload Billing/Inventory CSV or JSON] -->|POST /api/v1/ingest| B[Ingest API]
	B --> C[Normalization Service]
	C --> D[SQLite (resources, cost_records)]
	D --> E[Rule Engine]
	E --> F[RemediationRecommendation records]
	F --> G[Streamlit Dashboard / API GET /recommendations]
	G --> H[Operator reviews & runs CLI commands]
```

