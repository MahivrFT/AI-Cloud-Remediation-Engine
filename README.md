# AI Cloud Remediation Engine

A Python-based, API-first Azure Cost Optimizer & Remediation Engine MVP.

## What it includes
- FastAPI backend for cost ingestion, cost queries, remediation recommendations, and remediation simulation
- SQLite persistence with SQLAlchemy
- Mocked Azure cost ingestion from sample JSON data
- Rule-based optimizer for Azure resources
- Streamlit dashboard for cost summary and remediation workflows
- Pytest test coverage for ingestion, optimizer, and API endpoints

## Requirements
- Python 3.11+
- Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the API

```bash
uvicorn app.main:app --reload
```

## Run the dashboard

```bash
streamlit run dashboard/app.py
```

Configuration:
- Set the API endpoint via environment variable `API_URL` (preferred):

  - Linux/macOS:

    ```bash
    export API_URL="http://your-api-host:8000"
    streamlit run dashboard/app.py
    ```

  - Windows (PowerShell):

    ```powershell
    $env:API_URL = "http://your-api-host:8000"
    streamlit run dashboard/app.py
    ```

- Optional: create a Streamlit secrets file at `.streamlit/secrets.toml` with:

  ```toml
  API_URL = "http://your-api-host:8000"
  ```

The dashboard prefers the `API_URL` environment variable and falls back to Streamlit secrets if present. If neither is set, it defaults to `http://localhost:8000`.

## Use the MVP

1. Launch the API server
2. Load sample Azure cost data via `POST /ingest`
3. View cost records at `GET /costs`
4. Get remediation recommendations at `GET /recommendations`
5. Open the Streamlit dashboard for visualization and remediation actions

## Notes
- This MVP uses mocked Azure cost sample data in `sample_data/azure_costs.json`.
- The `data/costs.db` SQLite database is created on first startup.

## Architecture overview
The application is built as a thin FastAPI backend with a separate Streamlit dashboard. The backend uses SQLAlchemy for an SQLite datastore and separates concerns across:
- `app/api.py` for REST endpoints
- `app/db.py` for database sessions and initialization
- `app/models.py` for ORM schema
- `app/ingest.py` and `app/services/ingest_service.py` for ingestion pipelines
- `app/rules.py` and `app/optimizer.py` for rule evaluation and remediation
- `dashboard/app.py` for UI visualization and action workflows

## Setup
1. Install Python 3.11+.
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Install requirements:
   ```bash
   python -m pip install -r requirements.txt
   ```
4. Initialize the database once:
   ```bash
   python -c "from app.db import init_db; init_db()"
   ```

## How to run
- Start API:
  ```bash
  uvicorn app.main:app --reload
  ```
- Start dashboard:
  ```bash
  streamlit run dashboard/app.py
  ```
- Or run the batch helper on Windows:
  ```cmd
  start_engine.bat
  ```

## API endpoints
- `GET /health`
- `POST /api/v1/ingest`
- `GET /api/v1/costs`
- `GET /api/v1/recommendations`
- `POST /api/v1/upload`
- `POST /api/v1/analyze`
- `GET /api/v1/findings`
- `GET /api/v1/dashboard/summary`
- `POST /api/v1/remediation/execute`

## Sample screenshots
- Screenshot placeholder: add dashboard example screenshots here.
- Screenshot placeholder: add `/docs` Swagger UI screenshot here.

## Assumptions and limitations
- This MVP uses SQLite and local file-based storage for development.
- In production, replace the schema initialization with migration tooling like Alembic.
- The optimizer uses heuristic rules and sample Azure CLI command generation.
- The Streamlit dashboard assumes the API is available at `http://localhost:8000`.
