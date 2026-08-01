from collections.abc import Sequence

import httpx
import pytest

from app.config import Settings
from app.exceptions import SourceFetchError, SourceValidationError
from app.services.fetcher import SecureSourceFetcher


async def public_resolver(host: str) -> Sequence[str]:
    return ["93.184.216.34"]


async def test_blocks_private_ip() -> None:
    async def resolver(host: str) -> Sequence[str]:
        return ["127.0.0.1"]

    fetcher = SecureSourceFetcher(Settings(), resolver=resolver)
    try:
        with pytest.raises(SourceValidationError, match="không công khai"):
            await fetcher.validate_public_url("http://example.com")
    finally:
        await fetcher.close()


@pytest.mark.parametrize(
    "url,expected",
    [
        ("http://localhost/page", "Hostname nội bộ"),
        ("https://user:pass@example.com/page", "userinfo"),
        ("https://example.com:8080/page", "port 80 hoặc 443"),
    ],
)
async def test_blocks_unsafe_url_shapes(url: str, expected: str) -> None:
    fetcher = SecureSourceFetcher(Settings(), resolver=public_resolver)
    try:
        with pytest.raises(SourceValidationError, match=expected):
            await fetcher.validate_public_url(url)
    finally:
        await fetcher.close()


async def test_fetches_and_extracts_public_html() -> None:
    html = """
    <html><head><title>Tin thử nghiệm</title>
    <meta property="og:image" content="https://cdn.example.com/hero.jpg">
    <meta property="og:image:alt" content="Nhân viên đang làm việc tại hiện trường">
    </head>
    <body><article><h1>Tin thử nghiệm</h1><p>Đây là nội dung công khai đủ dài để
    bộ trích xuất có thể tạo một tài liệu nguồn hợp lệ cho pipeline phân tích.</p>
    <figure><img data-src="/images/scene.jpg" width="1200" height="800">
    <figcaption>Người dân theo dõi sự kiện.</figcaption></figure></article></body>
    </html>
    """

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            headers={"content-type": "text/html; charset=utf-8"},
            content=html.encode(),
            request=request,
        )

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    fetcher = SecureSourceFetcher(Settings(), client=client, resolver=public_resolver)
    try:
        document = await fetcher.fetch("source_1", "https://example.com/article")
        assert document.id == "source_1"
        assert "nội dung công khai" in document.content
        assert len(document.content_sha256) == 64
        assert [asset.kind for asset in document.media_assets] == ["hero", "article_image"]
        assert document.media_assets[0].alt_text == "Nhân viên đang làm việc tại hiện trường"
        assert str(document.media_assets[1].url) == "https://example.com/images/scene.jpg"
        assert document.media_assets[1].alt_text == "Người dân theo dõi sự kiện."
    finally:
        await client.aclose()


async def test_revalidates_redirect_target() -> None:
    async def resolver(host: str) -> Sequence[str]:
        return ["93.184.216.34"] if host == "example.com" else ["10.0.0.2"]

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            302,
            headers={"location": "http://internal.example/secret"},
            request=request,
        )

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    fetcher = SecureSourceFetcher(Settings(), client=client, resolver=resolver)
    try:
        with pytest.raises(SourceValidationError, match="không công khai"):
            await fetcher.fetch("source_1", "https://example.com/start")
    finally:
        await client.aclose()


async def test_rejects_oversized_source() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            headers={"content-type": "text/html", "content-length": "20000"},
            content=b"x",
            request=request,
        )

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    settings = Settings(max_source_bytes=10_000)
    fetcher = SecureSourceFetcher(settings, client=client, resolver=public_resolver)
    try:
        with pytest.raises(SourceFetchError, match="giới hạn kích thước"):
            await fetcher.fetch("source_1", "https://example.com/large")
    finally:
        await client.aclose()


async def test_filters_media_urls_that_resolve_to_private_networks() -> None:
    html = """
    <html><head><title>Tin có ảnh không an toàn</title>
    <meta property="og:image" content="http://internal.example/secret.jpg">
    </head><body><article><p>Nội dung bài viết công khai đủ dài để extractor tạo tài liệu
    hợp lệ nhưng media trỏ vào mạng nội bộ phải bị loại khỏi source package.</p></article></body>
    </html>
    """

    async def resolver(host: str) -> Sequence[str]:
        return ["10.0.0.5"] if host == "internal.example" else ["93.184.216.34"]

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            headers={"content-type": "text/html"},
            content=html.encode(),
            request=request,
        )

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    fetcher = SecureSourceFetcher(Settings(), client=client, resolver=resolver)
    try:
        document = await fetcher.fetch("source_1", "https://example.com/article")
        assert document.media_assets == []
    finally:
        await client.aclose()
