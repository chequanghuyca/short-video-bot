import hashlib
import re
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import urlparse

import trafilatura
from trafilatura.metadata import extract_metadata

from app.exceptions import SourceFetchError
from app.models import SourceDocument, SourceMedia
from app.services.media import extract_source_media


class _PlainTextHTMLParser(HTMLParser):
    """Small dependency-free fallback when article extraction returns no text."""

    _ignored_tags = {"script", "style", "noscript", "svg", "canvas"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._ignored_depth = 0
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in self._ignored_tags:
            self._ignored_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in self._ignored_tags and self._ignored_depth:
            self._ignored_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._ignored_depth == 0 and data.strip():
            self.parts.append(data.strip())


class ArticleExtractor:
    def __init__(self, max_chars: int, max_media_assets: int = 12) -> None:
        self.max_chars = max_chars
        self.max_media_assets = max_media_assets

    def from_html(self, source_id: str, url: str, html: str) -> SourceDocument:
        text = trafilatura.extract(
            html,
            url=url,
            output_format="txt",
            include_comments=False,
            include_tables=False,
            include_links=False,
            include_images=False,
            favor_precision=True,
        )
        if not text:
            parser = _PlainTextHTMLParser()
            parser.feed(html)
            text = "\n".join(parser.parts)

        content = self._normalize_text(text or "")[: self.max_chars].strip()
        if len(content) < 50:
            raise SourceFetchError(f"Không trích được đủ nội dung từ {url}")

        metadata = extract_metadata(html, default_url=url)
        title = self._metadata_value(metadata, "title") or self._fallback_title(url)
        author = self._metadata_value(metadata, "author")
        published_at = self._metadata_value(metadata, "date")
        media_assets = extract_source_media(
            source_id=source_id,
            base_url=url,
            html=html,
            max_assets=self.max_media_assets,
        )

        return self._document(
            source_id=source_id,
            url=url,
            title=title,
            author=author,
            published_at=published_at,
            content=content,
            media_assets=media_assets,
        )

    def from_manual_text(self, source_id: str, text: str) -> SourceDocument:
        content = self._normalize_text(text)[: self.max_chars].strip()
        if len(content) < 50:
            raise SourceFetchError("manual_text không có đủ nội dung để phân tích")
        return self._document(
            source_id=source_id,
            url=None,
            title="Nội dung do người dùng cung cấp",
            author=None,
            published_at=None,
            content=content,
            media_assets=[],
        )

    @staticmethod
    def _metadata_value(metadata: object, name: str) -> str | None:
        value = getattr(metadata, name, None) if metadata else None
        if value is None:
            return None
        normalized = str(value).strip()
        return normalized or None

    @staticmethod
    def _fallback_title(url: str) -> str:
        parsed = urlparse(url)
        tail = parsed.path.rstrip("/").split("/")[-1]
        return tail.replace("-", " ").replace("_", " ").strip() or parsed.netloc

    @staticmethod
    def _normalize_text(text: str) -> str:
        text = text.replace("\x00", " ")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    @staticmethod
    def _document(
        *,
        source_id: str,
        url: str | None,
        title: str,
        author: str | None,
        published_at: str | None,
        content: str,
        media_assets: list[SourceMedia],
    ) -> SourceDocument:
        return SourceDocument(
            id=source_id,
            url=url,
            title=title[:500],
            author=author[:300] if author else None,
            published_at=published_at[:100] if published_at else None,
            fetched_at=datetime.now(timezone.utc).isoformat(),
            content=content,
            content_sha256=hashlib.sha256(content.encode("utf-8")).hexdigest(),
            media_assets=media_assets,
        )
