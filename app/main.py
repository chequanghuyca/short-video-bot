import logging
import uuid
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.api import router
from app.config import Settings, get_settings
from app.exceptions import (
    OpenRouterConfigurationError,
    OpenRouterError,
    OpenRouterRateLimitError,
    PipelineError,
    SourceFetchError,
    SourceValidationError,
)
from app.services.fetcher import SecureSourceFetcher
from app.services.openrouter import OpenRouterClient
from app.services.pipeline import PromptGenerationPipeline

logger = logging.getLogger("short_video_bot")


def create_app(
    *,
    settings: Settings | None = None,
    pipeline: PromptGenerationPipeline | None = None,
) -> FastAPI:
    runtime_settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        application.state.settings = runtime_settings
        owns_pipeline = pipeline is None
        application.state.pipeline = pipeline or PromptGenerationPipeline(
            runtime_settings,
            SecureSourceFetcher(runtime_settings),
            OpenRouterClient(runtime_settings),
        )
        try:
            yield
        finally:
            if owns_pipeline:
                await application.state.pipeline.close()

    application = FastAPI(
        title=runtime_settings.app_name,
        version=runtime_settings.app_version,
        description=(
            "Nhận URL hoặc văn bản, trích evidence và sinh prompt dựng video ngắn cho Codex."
        ),
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )
    application.include_router(router)

    @application.middleware("http")
    async def request_id_middleware(request: Request, call_next):  # type: ignore[no-untyped-def]
        request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response

    @application.exception_handler(SourceValidationError)
    @application.exception_handler(SourceFetchError)
    async def source_error_handler(request: Request, exc: Exception) -> JSONResponse:
        return _error_response(request, status.HTTP_422_UNPROCESSABLE_ENTITY, str(exc))

    @application.exception_handler(OpenRouterConfigurationError)
    async def configuration_error_handler(request: Request, exc: Exception) -> JSONResponse:
        return _error_response(request, status.HTTP_503_SERVICE_UNAVAILABLE, str(exc))

    @application.exception_handler(OpenRouterRateLimitError)
    async def rate_limit_error_handler(request: Request, exc: Exception) -> JSONResponse:
        return _error_response(request, status.HTTP_503_SERVICE_UNAVAILABLE, str(exc))

    @application.exception_handler(OpenRouterError)
    async def openrouter_error_handler(request: Request, exc: Exception) -> JSONResponse:
        return _error_response(request, status.HTTP_502_BAD_GATEWAY, str(exc))

    @application.exception_handler(PipelineError)
    async def pipeline_error_handler(request: Request, exc: Exception) -> JSONResponse:
        return _error_response(request, status.HTTP_502_BAD_GATEWAY, str(exc))

    return application


def _error_response(request: Request, status_code: int, detail: str) -> JSONResponse:
    request_id = getattr(request.state, "request_id", "unknown")
    logger.warning("request_failed status=%s request_id=%s", status_code, request_id)
    return JSONResponse(
        status_code=status_code,
        content={"detail": detail, "request_id": request_id},
    )


app = create_app()
