from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from starlette.requests import Request
import logging


def setup_exception_handlers(app: FastAPI, logger: logging.Logger):
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        logger.error("HTTP error: %s %s", request.url, exc.detail)
        return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        logger.exception("Unhandled exception while processing %s", request.url)
        return JSONResponse(
            {"detail": "An internal error occurred."},
            status_code=500,
        )
