from unittest.mock import AsyncMock

import httpx

from app.config import Settings
from app.main import create_app
from tests.factories import make_response


async def request_with_lifespan(app, method: str, path: str, **kwargs):  # type: ignore[no-untyped-def]
    async with app.router.lifespan_context(app):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.request(method, path, **kwargs)


async def test_studio_health_and_swagger_are_available_without_openrouter_key() -> None:
    fake_pipeline = AsyncMock()
    app = create_app(
        settings=Settings(app_api_key="", openrouter_api_key=""),
        pipeline=fake_pipeline,
    )

    health = await request_with_lifespan(app, "GET", "/health")
    docs = await request_with_lifespan(app, "GET", "/docs")
    home = await request_with_lifespan(app, "GET", "/")
    guide = await request_with_lifespan(app, "GET", "/huong-dan.html")
    config = await request_with_lifespan(app, "GET", "/v1/config")
    ready = await request_with_lifespan(app, "GET", "/ready")

    assert health.status_code == 200
    assert docs.status_code == 200
    assert home.status_code == 200
    assert guide.status_code == 200
    assert guide.headers["content-type"].startswith("text/html")
    assert "Short Video Studio" in guide.text
    assert 'id="generator-form"' in guide.text
    assert 'id="openrouter-key"' in guide.text
    assert "news_media_showcase" in guide.text
    assert "source_first" in guide.text
    assert "source_media_rights_confirmed" in guide.text
    assert 'fetch("/v1/prompt-packages"' in guide.text
    assert "X-OpenRouter-API-Key" in guide.text
    assert config.status_code == 200
    assert config.json()["server_openrouter_key_configured"] is False
    assert config.json()["app_auth_enabled"] is False
    assert config.json()["template_presets"] == [
        "cinematic_editorial",
        "news_media_showcase",
    ]
    assert config.json()["visual_asset_policies"] == [
        "source_first",
        "photorealistic",
        "original_graphics",
    ]
    assert ready.status_code == 503


async def test_generate_requires_configured_app_api_key() -> None:
    fake_pipeline = AsyncMock()
    app = create_app(
        settings=Settings(app_api_key="app-secret", openrouter_api_key="llm-secret"),
        pipeline=fake_pipeline,
    )
    payload = {"manual_text": "Nội dung hợp lệ " * 20}

    unauthorized = await request_with_lifespan(app, "POST", "/v1/prompt-packages", json=payload)
    assert unauthorized.status_code == 401


async def test_generate_returns_prompt_package() -> None:
    fake_pipeline = AsyncMock()
    fake_pipeline.generate.return_value = make_response()
    app = create_app(
        settings=Settings(app_api_key="app-secret", openrouter_api_key="llm-secret"),
        pipeline=fake_pipeline,
    )

    response = await request_with_lifespan(
        app,
        "POST",
        "/v1/prompt-packages",
        headers={"X-API-Key": "app-secret"},
        json={"manual_text": "Nội dung hợp lệ " * 20},
    )

    assert response.status_code == 201
    assert response.json()["id"] == "pkg_test123456"
    assert response.json()["prompt_version"] == "2.2"
    request = fake_pipeline.generate.call_args.args[0]
    fake_pipeline.generate.assert_awaited_once_with(request, openrouter_api_key=None)


async def test_generate_forwards_request_scoped_openrouter_key() -> None:
    fake_pipeline = AsyncMock()
    fake_pipeline.generate.return_value = make_response()
    app = create_app(
        settings=Settings(app_api_key="", openrouter_api_key=""),
        pipeline=fake_pipeline,
    )

    response = await request_with_lifespan(
        app,
        "POST",
        "/v1/prompt-packages",
        headers={"X-OpenRouter-API-Key": "request-secret"},
        json={"manual_text": "Nội dung hợp lệ " * 20},
    )

    assert response.status_code == 201
    request = fake_pipeline.generate.call_args.args[0]
    fake_pipeline.generate.assert_awaited_once_with(
        request,
        openrouter_api_key="request-secret",
    )
