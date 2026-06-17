# Database Design — SQLite Schema

Overview
- Small, local SQLite DB for development. Tables are normalized for resource inventory and cost records with relationships to recommendations.

Tables
- resources
  - id: integer PK
  - provider: text (e.g., azure)
  - subscription_id: text
  - resource_group: text
  - name: text
  - resource_type: text (e.g., Microsoft.Compute/virtualMachines)
  - properties: json/text (raw provider resource JSON)
  - tags: json/text
  - created_at: datetime

- cost_records
  - id: integer PK
  - resource_id: integer FK -> resources.id (nullable)
  - cost_date: date
  - amount: numeric
  - currency: text
  - meter: text
  - usage_quantity: numeric
  - metadata: json/text

- recommendations
  - id: integer PK
  - cost_record_id: integer FK -> cost_records.id (nullable)
  - resource_id: integer FK -> resources.id (nullable)
  - rule_id: text
  - title: text
  - details: text
  - estimated_monthly_savings: numeric
  - remediation_command: text
  - status: text (pending|applied|ignored)
  - created_at: datetime

Indexes
- resources: index on (provider, subscription_id, resource_type)
- cost_records: index on (cost_date, resource_id)

Notes
- Use SQLAlchemy models in `app/models.py` and repository patterns in `app/repositories/` for access.
- For production, migrate schema to Postgres and run Alembic migrations.
