import asyncio
import ipaddress
import socket
from collections.abc import Awaitable, Callable, Sequence
from urllib.parse import urljoin, urlsplit

import httpx

from app.config import Settings
from app.exceptions import SourceFetchError, SourceValidationError
from app.models import SourceDocument
from app.services.extractor import ArticleExtractor

Resolver = Callable[[str], Awaitable[Sequence[str]]]


class SecureSourceFetcher:
    """Download public HTML sources with bounded, SSRF-aware defaults."""

    _allowed_content_types = {
        "text/html",
        "text/plain",
        "application/xhtml+xml",
    }
    _blocked_host_suffixes = (".local", ".internal", ".localhost")

    def __init__(
        self,
        settings: Settings,
        *,
        client: httpx.AsyncClient | None = None,
        resolver: Resolver | None = None,
    ) -> None:
        self.settings = settings
        self.extractor = ArticleExtractor(
            settings.max_source_chars,
            settings.max_media_assets_per_source,
        )
        self._owns_client = client is None
        self.client = client or httpx.AsyncClient(
            timeout=httpx.Timeout(settings.request_timeout_seconds),
            follow_redirects=False,
            trust_env=False,
            headers={
                "User-Agent": "ShortVideoBot/0.1 (+public-source-analysis)",
                "Accept": "text/html,text/plain,application/xhtml+xml;q=0.9",
            },
        )
        self._resolver = resolver or self._resolve_host

    async def close(self) -> None:
        if self._owns_client:
            await self.client.aclose()

    async def fetch(self, source_id: str, url: str) -> SourceDocument:
        current_url = url
        for redirect_index in range(self.settings.max_redirects + 1):
            await self.validate_public_url(current_url)
            try:
                async with self.client.stream("GET", current_url) as response:
                    if response.status_code in {301, 302, 303, 307, 308}:
                        location = response.headers.get("location")
                        if not location:
                            raise SourceFetchError(
                                f"Redirect không có Location header: {current_url}"
                            )
                        if redirect_index >= self.settings.max_redirects:
                            raise SourceFetchError(
                                f"Nguồn vượt quá {self.settings.max_redirects} redirects"
                            )
                        current_url = urljoin(current_url, location)
                        continue

                    if response.status_code >= 400:
                        raise SourceFetchError(
                            f"Nguồn trả HTTP {response.status_code}: {current_url}"
                        )

                    content_type = response.headers.get("content-type", "")
                    media_type = content_type.split(";", 1)[0].strip().lower()
                    if media_type and media_type not in self._allowed_content_types:
                        raise SourceFetchError(
                            f"Content-Type không được hỗ trợ: {media_type or 'unknown'}"
                        )

                    body = await self._read_bounded(response)
                    encoding = response.encoding or "utf-8"
                    html = body.decode(encoding, errors="replace")
                    document = self.extractor.from_html(source_id, current_url, html)
                    return await self._filter_safe_media(document)
            except httpx.TimeoutException as exc:
                raise SourceFetchError(f"Hết thời gian tải nguồn: {current_url}") from exc
            except httpx.HTTPError as exc:
                raise SourceFetchError(f"Không thể tải nguồn {current_url}: {exc}") from exc

        raise SourceFetchError(f"Không thể tải nguồn: {url}")

    def from_manual_text(self, source_id: str, text: str) -> SourceDocument:
        return self.extractor.from_manual_text(source_id, text)

    async def validate_public_url(self, url: str) -> None:
        parsed = urlsplit(url)
        if parsed.scheme.lower() not in {"http", "https"}:
            raise SourceValidationError("Chỉ hỗ trợ URL http hoặc https")
        if not parsed.hostname:
            raise SourceValidationError("URL phải có hostname")
        if parsed.username or parsed.password:
            raise SourceValidationError("URL chứa userinfo không được hỗ trợ")

        try:
            port = parsed.port
        except ValueError as exc:
            raise SourceValidationError("Port trong URL không hợp lệ") from exc
        if port is not None and port not in {80, 443}:
            raise SourceValidationError("Chỉ cho phép port 80 hoặc 443")

        host = parsed.hostname.rstrip(".").lower()
        if host == "localhost" or host.endswith(self._blocked_host_suffixes):
            raise SourceValidationError("Hostname nội bộ không được phép")

        addresses = await self._resolver(host)
        if not addresses:
            raise SourceValidationError("Không resolve được hostname")
        for address in addresses:
            try:
                ip = ipaddress.ip_address(address)
            except ValueError as exc:
                raise SourceValidationError("DNS trả về địa chỉ IP không hợp lệ") from exc
            if not ip.is_global:
                raise SourceValidationError(f"Địa chỉ IP không công khai bị chặn: {ip}")

    async def _read_bounded(self, response: httpx.Response) -> bytes:
        declared_length = response.headers.get("content-length")
        if declared_length:
            try:
                if int(declared_length) > self.settings.max_source_bytes:
                    raise SourceFetchError("Nguồn vượt quá giới hạn kích thước")
            except ValueError:
                pass

        chunks: list[bytes] = []
        total = 0
        async for chunk in response.aiter_bytes():
            total += len(chunk)
            if total > self.settings.max_source_bytes:
                raise SourceFetchError("Nguồn vượt quá giới hạn kích thước")
            chunks.append(chunk)
        return b"".join(chunks)

    async def _filter_safe_media(self, document: SourceDocument) -> SourceDocument:
        safe_assets = []
        validation_cache: dict[tuple[str, str, int | None], bool] = {}
        for asset in document.media_assets:
            parsed = urlsplit(str(asset.url))
            origin = (parsed.scheme, parsed.hostname or "", parsed.port)
            is_safe = validation_cache.get(origin)
            if is_safe is None:
                try:
                    await self.validate_public_url(str(asset.url))
                    is_safe = True
                except SourceValidationError:
                    is_safe = False
                validation_cache[origin] = is_safe
            if is_safe:
                safe_assets.append(asset)
        return document.model_copy(update={"media_assets": safe_assets})

    @staticmethod
    async def _resolve_host(host: str) -> Sequence[str]:
        def resolve() -> Sequence[str]:
            try:
                direct_ip = ipaddress.ip_address(host)
                return [str(direct_ip)]
            except ValueError:
                pass

            try:
                answers = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
            except socket.gaierror as exc:
                raise SourceValidationError(f"DNS lookup thất bại cho {host}") from exc
            return sorted({answer[4][0] for answer in answers})

        return await asyncio.to_thread(resolve)
