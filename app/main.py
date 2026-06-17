from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI
from app.api import router
from app.db import init_db
from app.logging import setup_logging
from app.exceptions import setup_exception_handlers

logger = setup_logging()

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    logger.info("Database schema initialized")
    yield

app = FastAPI(title="Azure Cost Optimizer & Remediation Engine", lifespan=lifespan)
app.include_router(router)
setup_exception_handlers(app, logger)

@app.get("/health")
def health_check():
    return {"status": "healthy"}
