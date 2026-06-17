# API Specification

Base: `/api/v1`

Endpoints

- POST `/api/v1/ingest`
  - Description: Accepts billing exports (CSV or JSON) and inventory files. Stores normalized resources and cost records.
  - Request: multipart/form-data with `file` and optional `provider` (default: azure).
  - Response: 200 OK, list of created `CostRecord` objects.

- GET `/api/v1/costs`
  - Description: Returns paginated cost records.
  - Query: `start_date`, `end_date`, `resource_type`, `page`, `per_page`.
  - Response: Paginated `CostRecord` objects.

- GET `/api/v1/recommendations`
  - Description: Run rule engine (or return cached) and return recommendations.
  - Query: `provider`, `fresh=true|false` (force recalculation)
  - Response: list of `RemediationRecommendation` objects.

- GET `/api/v1/recommendations/{id}`
  - Response: Single recommendation object.

- POST `/api/v1/remediation/execute`
  - Description: Marks a recommendation as `applied` and returns the CLI command. (Execution NOT performed by default; this design returns the command to run.)
  - Request: { recommendation_id: int, action: string }
  - Response: { status: applied, recommendation_id, command }

Schemas (high level)
- CostRecord: id, resource_id, cost_date, amount, currency, meter, usage_quantity
- Resource: id, provider, subscription_id, resource_group, name, resource_type, properties, tags
- RemediationRecommendation: id, resource_id, rule_id, title, details, estimated_monthly_savings, remediation_command, status

Security
- Token-based auth (JWT or API key) via FastAPI dependencies. For MVP, optional API key via `API_KEY` env var.

Validation
- Use Pydantic models for request validation; canonical ingestion pipeline validates and normalizes input rows.
