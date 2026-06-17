@echo off
REM Start engine: create venv, install deps, initialize DB, run API and Streamlit dashboard
if not exist .venv (
    python -m venv .venv
)
call .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -c "from app.db import init_db; init_db()"
start "API" cmd /k ".venv\Scripts\python -m uvicorn app.main:app --reload"
timeout /t 5 /nobreak >nul
start "Browser" "http://127.0.0.1:8000/docs"
start "Dashboard" cmd /k ".venv\Scripts\python -m streamlit run dashboard/app.py"
timeout /t 5 /nobreak >nul
start "DashboardBrowser" "http://localhost:8501"
