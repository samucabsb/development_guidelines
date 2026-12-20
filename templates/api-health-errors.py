"""Referência mínima FastAPI (T2–T5): lifespan, /health/live, /health/ready e erro RFC 9457.

Copie e adapte ao seu app. Não expõe stack trace nem detalhes internos ao cliente.
"""

from __future__ import annotations

import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)
APP_COMMIT_SHA = os.getenv("APP_COMMIT_SHA", "dev")
APP_ENV = os.getenv("APP_ENV", "local")


def _problem_response(
    *,
    status: int,
    title: str,
    detail: str,
    instance: str,
    problem_type: str = "about:blank",
) -> JSONResponse:
    """Retorna resposta padronizada RFC 9457 (Problem Details)."""
    return JSONResponse(
        status_code=status,
        media_type="application/problem+json",
        content={
            "type": problem_type,
            "title": title,
            "status": status,
            "detail": detail,
            "instance": instance,
        },
    )


async def _check_dependencies() -> bool:
    """Substitua por ping real ao banco/pool (com timeout curto) em T2+."""
    return True


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Inicialize pools HTTP/DB uma única vez e feche no graceful shutdown."""
    logger.info("app_starting", extra={"env": APP_ENV, "commit_sha": APP_COMMIT_SHA})
    try:
        yield
    finally:
        logger.info("app_stopping", extra={"env": APP_ENV, "commit_sha": APP_COMMIT_SHA})


is_local = APP_ENV == "local"
app = FastAPI(
    lifespan=lifespan,
    docs_url="/docs" if is_local else None,
    redoc_url="/redoc" if is_local else None,
    openapi_url="/openapi.json" if is_local else None,
)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    return _problem_response(
        status=exc.status_code,
        title="Erro na requisição",
        detail=str(exc.detail),
        instance=request.url.path,
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error(
        "unhandled_exception",
        extra={"error_type": type(exc).__name__, "path": request.url.path},
    )
    return _problem_response(
        status=500,
        title="Erro interno do servidor",
        detail="Não foi possível concluir a requisição. Tente novamente.",
        instance=request.url.path,
    )


@app.get("/health/live")
async def health_live() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health/ready")
async def health_ready() -> JSONResponse:
    if not await _check_dependencies():
        return _problem_response(
            status=503,
            title="Serviço indisponível",
            detail="Dependências ainda não estão prontas.",
            instance="/health/ready",
        )
    return JSONResponse(status_code=200, content={"status": "ready"})


@app.get("/status")
async def status() -> dict[str, str]:
    return {"status": "ok", "env": APP_ENV, "commit_sha": APP_COMMIT_SHA}
