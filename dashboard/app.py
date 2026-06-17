import json
import os
import streamlit as st
import requests
from datetime import datetime

# Prefer environment variable first; fall back to Streamlit secrets when available.
# This avoids StreamlitSecretNotFoundError if no secrets.toml exists.
API_URL = os.getenv("API_URL")
if not API_URL:
    try:
        API_URL = st.secrets.get("api_url") or st.secrets.get("API_URL")
    except Exception:
        API_URL = None
API_URL = API_URL or "http://localhost:8000"


def fetch_summary():
    response = requests.get(f"{API_URL}/api/v1/dashboard/summary")
    response.raise_for_status()
    return response.json()


def fetch_costs():
    response = requests.get(f"{API_URL}/api/v1/costs")
    response.raise_for_status()
    return response.json()


def fetch_findings():
    response = requests.get(f"{API_URL}/api/v1/findings")
    response.raise_for_status()
    return response.json()


def ingest_sample_data():
    response = requests.post(f"{API_URL}/api/v1/ingest")
    response.raise_for_status()
    return response.json()


def refresh_analysis():
    response = requests.post(f"{API_URL}/api/v1/analyze")
    response.raise_for_status()
    return response.json()


def apply_recommendation(recommendation_id: int):
    response = requests.post(
        f"{API_URL}/api/v1/remediation/execute",
        json={"recommendation_id": recommendation_id, "action": "applied"},
    )
    response.raise_for_status()
    return response.json()


def format_currency(value: float) -> str:
    return f"${value:,.2f}"


st.set_page_config(page_title="Azure Cost Optimizer Dashboard", layout="wide")
st.title("Azure Cost Optimizer & Remediation Dashboard")

left, center, right = st.columns([1, 2, 1])
with left:
    st.subheader("Controls")
    if st.button("Ingest sample Azure cost data"):
        try:
            ingest_sample_data()
            st.success("Sample data ingested successfully.")
        except Exception as exc:
            st.error(f"Ingestion failed: {exc}")

    if st.button("Run analysis"):
        try:
            refresh_analysis()
            st.success("Cost analysis completed.")
        except Exception as exc:
            st.error(f"Analysis failed: {exc}")

    st.markdown("---")
    st.markdown("### API status")
    try:
        health = requests.get(f"{API_URL}/health")
        if health.ok:
            st.success("API is healthy")
        else:
            st.warning(f"API responded with status {health.status_code}")
    except Exception as exc:
        st.error(f"Cannot reach API at {API_URL}: {exc}")

with center:
    st.subheader("Dashboard summary")
    try:
        summary = fetch_summary()
        metrics = st.columns(4)
        metrics[0].metric("Resources", summary.get("total_resources", 0))
        metrics[1].metric("Findings", summary.get("total_findings", 0))
        metrics[2].metric("Savings", format_currency(summary.get("estimated_monthly_savings", 0.0)))
        metrics[3].metric("API host", API_URL)
    except Exception as exc:
        st.error(f"Unable to load summary: {exc}")

with right:
    st.subheader("Quick links")
    st.markdown("- Use the\n  **Run analysis** button after ingesting data")
    st.markdown("- Open API docs at `http://localhost:8000/docs`")
    st.markdown("- Review findings and apply remediation actions")

st.markdown("---")

try:
    costs = fetch_costs()
    st.subheader("Cost analysis")
    total_cost = sum(item.get("cost", 0.0) for item in costs)
    top_costs = sorted(costs, key=lambda item: item.get("cost", 0.0), reverse=True)[:10]
    if top_costs:
        st.markdown("#### Top 10 cost records")
        st.dataframe(top_costs)
        st.markdown("#### Cost distribution")
        chart_values = [item.get("cost", 0.0) for item in top_costs]
        st.bar_chart(chart_values)
    else:
        st.info("No cost records have been ingested yet.")
except Exception as exc:
    st.error(f"Unable to load cost records: {exc}")

st.markdown("---")

try:
    findings = fetch_findings()
    st.subheader("Resource findings and recommendations")
    if findings:
        st.dataframe(findings)
        applied = len([item for item in findings if item.get("status") == "applied"])
        st.markdown(f"**Applied recommendations:** {applied}")
        st.markdown(f"**Open recommendations:** {len(findings) - applied}")
    else:
        st.info("No findings available yet. Run ingestion and analysis to populate recommendations.")
except Exception as exc:
    st.error(f"Unable to load findings: {exc}")
