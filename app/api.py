import secrets
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import FileResponse
from fastapi.security import APIKeyHeader

from app.config import Settings
from app.models import (
    AppConfigResponse,
    HealthResponse,
    PromptPackageRequest,
    PromptPackageResponse,
    ReadinessResponse,
    TemplatePreset,
    VisualAssetPolicy,
)
from app.services.pipeline import PromptGenerationPipeline

router = APIRouter()
app_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
openrouter_key_header = APIKeyHeader(name="X-OpenRouter-API-Key", auto_error=False)
guide_path = Path(__file__).parent / "static" / "huong-dan.html"


def get_runtime_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_pipeline(request: Request) -> PromptGenerationPipeline:
    return request.app.state.pipeline


def verify_app_api_key(
    request: Request,
    provided_key: str | None = Depends(app_key_header),
) -> None:
    settings: Settings = request.app.state.settings
    if not settings.app_auth_enabled:
        return
    expected = settings.app_api_key.get_secret_value()  # type: ignore[union-attr]
    if not provided_key or not secrets.compare_digest(provided_key, expected):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="X-API-Key không hợp lệ",
        )


@router.get(
    "/",
    response_class=FileResponse,
    include_in_schema=False,
)
async def home() -> FileResponse:
    return FileResponse(guide_path, media_type="text/html; charset=utf-8")


@router.get(
    "/huong-dan.html",
    response_class=FileResponse,
    include_in_schema=False,
)
async def user_guide() -> FileResponse:
    return FileResponse(guide_path, media_type="text/html; charset=utf-8")


@router.get("/health", response_model=HealthResponse, tags=["Operations"])
async def health(settings: Settings = Depends(get_runtime_settings)) -> HealthResponse:
    return HealthResponse(version=settings.app_version, environment=settings.app_env)


@router.get("/v1/config", response_model=AppConfigResponse, tags=["Operations"])
async def app_config(settings: Settings = Depends(get_runtime_settings)) -> AppConfigResponse:
    return AppConfigResponse(
        model=settings.openrouter_model,
        server_openrouter_key_configured=settings.openrouter_configured,
        app_auth_enabled=settings.app_auth_enabled,
        max_urls=settings.max_urls,
        max_source_chars=settings.max_source_chars,
        max_total_source_chars=settings.max_total_source_chars,
        max_media_assets_per_source=settings.max_media_assets_per_source,
        template_presets=list(TemplatePreset),
        visual_asset_policies=list(VisualAssetPolicy),
    )


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    responses={503: {"model": ReadinessResponse}},
    tags=["Operations"],
)
async def readiness(settings: Settings = Depends(get_runtime_settings)) -> ReadinessResponse:
    if not settings.openrouter_configured:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=ReadinessResponse(
                status="not_ready",
                openrouter_configured=False,
                model=settings.openrouter_model,
            ).model_dump(),
        )
    return ReadinessResponse(
        status="ready",
        openrouter_configured=True,
        model=settings.openrouter_model,
    )


@router.post(
    "/v1/prompt-packages",
    response_model=PromptPackageResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(verify_app_api_key)],
    responses={
        401: {"description": "App API key không hợp lệ"},
        422: {"description": "Nguồn hoặc payload không hợp lệ"},
        502: {"description": "Không tạo được package từ nguồn/model"},
        503: {"description": "OpenRouter chưa cấu hình hoặc đang rate-limit"},
    },
    tags=["Prompt Packages"],
)
async def create_prompt_package(
    payload: PromptPackageRequest,
    pipeline: PromptGenerationPipeline = Depends(get_pipeline),
    provided_openrouter_key: str | None = Depends(openrouter_key_header),
) -> PromptPackageResponse:
    return await pipeline.generate(payload, openrouter_api_key=provided_openrouter_key)
