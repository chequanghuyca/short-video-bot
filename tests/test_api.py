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


async def test_health_and_swagger_are_available_without_openrouter_key() -> None:
    fake_pipeline = AsyncMock()
    app = create_app(settings=Settings(openrouter_api_key=""), pipeline=fake_pipeline)

    health = await request_with_lifespan(app, "GET", "/health")
    docs = await request_with_lifespan(app, "GET", "/docs")
    guide = await request_with_lifespan(app, "GET", "/huong-dan.html")
    ready = await request_with_lifespan(app, "GET", "/ready")

    assert health.status_code == 200
    assert docs.status_code == 200
    assert guide.status_code == 200
    assert guide.headers["content-type"].startswith("text/html")
    assert "Hướng dẫn sử dụng" in guide.text
    assert "Khi nào xóa" in guide.text
    for request_field in (
        "manual_text",
        "platforms",
        "duration_seconds",
        "content_angle",
        "brand.primary_color",
    ):
        assert request_field in guide.text
    assert "--brand: #e7a35b" in guide.text
    assert "Mặc định 55" in guide.text
    assert "GPT-5.6 Sol" in guide.text
    assert "không dựng dạng slideshow" in guide.text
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
    assert response.json()["prompt_version"] == "2.0"
    fake_pipeline.generate.assert_awaited_once()
