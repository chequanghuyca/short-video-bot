from __future__ import annotations

import re
from dataclasses import dataclass
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, urlunsplit

from app.models import SourceMedia


@dataclass
class _MediaCandidate:
    url: str
    kind: str
    alt_text: str | None
    width: int | None
    height: int | None


class _ArticleMediaParser(HTMLParser):
    """Collect useful editorial images without downloading untrusted media."""

    _image_meta_keys = {
        "og:image",
        "og:image:url",
        "twitter:image",
        "twitter:image:src",
    }
    _image_alt_meta_keys = {"og:image:alt", "twitter:image:alt"}
    _blocked_basename_tokens = {
        "advert",
        "avatar",
        "badge",
        "banner",
        "emoji",
        "icon",
        "logo",
        "pixel",
        "placeholder",
        "sprite",
        "tracking",
    }

    def __init__(self, base_url: str, max_assets: int) -> None:
        super().__init__(convert_charrefs=True)
        self.base_url = base_url
        self.max_assets = max_assets
        self.candidates: list[_MediaCandidate] = []
        self._seen_urls: dict[str, int] = {}
        self._last_hero_index: int | None = None
        self._figure_depth = 0
        self._figure_image_index: int | None = None
        self._figcaption_depth = 0
        self._figcaption_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        attributes = {key.lower(): value for key, value in attrs if value is not None}
        if tag == "meta":
            key = (attributes.get("property") or attributes.get("name") or "").lower()
            content = attributes.get("content")
            if key in self._image_meta_keys and content:
                index = self._add_candidate(
                    url=content,
                    kind="hero",
                    alt_text=None,
                    width=None,
                    height=None,
                )
                if index is not None:
                    self._last_hero_index = index
            elif key in self._image_alt_meta_keys and content and self._last_hero_index is not None:
                self._set_alt_text(self._last_hero_index, content)
            return

        if tag == "figure":
            self._figure_depth += 1
            if self._figure_depth == 1:
                self._figure_image_index = None
            return

        if tag == "figcaption" and self._figure_depth:
            self._figcaption_depth += 1
            self._figcaption_parts = []
            return

        if tag != "img":
            return

        source = self._best_image_source(attributes)
        if not source:
            return
        index = self._add_candidate(
            url=source,
            kind="article_image",
            alt_text=attributes.get("alt") or attributes.get("title"),
            width=self._parse_dimension(attributes.get("width")),
            height=self._parse_dimension(attributes.get("height")),
        )
        if index is not None and self._figure_depth:
            self._figure_image_index = index

    def handle_data(self, data: str) -> None:
        if self._figcaption_depth and data.strip():
            self._figcaption_parts.append(data.strip())

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "figcaption" and self._figcaption_depth:
            caption = self._normalize_text(" ".join(self._figcaption_parts))
            if caption and self._figure_image_index is not None:
                self._set_alt_text(self._figure_image_index, caption, overwrite=False)
            self._figcaption_depth -= 1
            self._figcaption_parts = []
        elif tag == "figure" and self._figure_depth:
            self._figure_depth -= 1
            if self._figure_depth == 0:
                self._figure_image_index = None

    def _add_candidate(
        self,
        *,
        url: str,
        kind: str,
        alt_text: str | None,
        width: int | None,
        height: int | None,
    ) -> int | None:
        normalized_url = self._normalize_url(url)
        if not normalized_url:
            return None
        existing_index = self._seen_urls.get(normalized_url)
        if existing_index is not None:
            existing = self.candidates[existing_index]
            if kind == "hero":
                existing.kind = "hero"
            if alt_text:
                self._set_alt_text(existing_index, alt_text, overwrite=False)
            existing.width = existing.width or width
            existing.height = existing.height or height
            return existing_index
        if len(self.candidates) >= self.max_assets:
            return None
        if width and height and (width < 200 or height < 120):
            return None

        index = len(self.candidates)
        self.candidates.append(
            _MediaCandidate(
                url=normalized_url,
                kind=kind,
                alt_text=self._normalize_text(alt_text),
                width=width,
                height=height,
            )
        )
        self._seen_urls[normalized_url] = index
        return index

    def _normalize_url(self, value: str) -> str | None:
        raw = value.strip()
        if not raw or raw.startswith(("data:", "blob:", "javascript:")):
            return None
        absolute = urljoin(self.base_url, raw)
        parsed = urlsplit(absolute)
        if parsed.scheme.lower() not in {"http", "https"} or not parsed.hostname:
            return None
        try:
            port = parsed.port
        except ValueError:
            return None
        if parsed.username or parsed.password or (port is not None and port not in {80, 443}):
            return None
        basename = parsed.path.rstrip("/").rsplit("/", 1)[-1].lower()
        basename_tokens = set(filter(None, re.split(r"[^a-z0-9]+", basename)))
        if basename_tokens & self._blocked_basename_tokens:
            return None
        if basename.endswith(".svg"):
            return None
        return urlunsplit((parsed.scheme.lower(), parsed.netloc, parsed.path, parsed.query, ""))

    @classmethod
    def _best_image_source(cls, attributes: dict[str, str]) -> str | None:
        srcset = attributes.get("data-srcset") or attributes.get("srcset")
        if srcset:
            candidates: list[tuple[float, str]] = []
            for item in srcset.split(","):
                parts = item.strip().split()
                if not parts:
                    continue
                score = 1.0
                if len(parts) > 1:
                    descriptor = parts[-1].lower()
                    try:
                        score = float(descriptor.rstrip("wx"))
                    except ValueError:
                        score = 1.0
                candidates.append((score, parts[0]))
            if candidates:
                return max(candidates, key=lambda candidate: candidate[0])[1]
        for key in ("data-original", "data-lazy-src", "data-src", "src"):
            value = attributes.get(key)
            if value:
                return value
        return None

    @staticmethod
    def _parse_dimension(value: str | None) -> int | None:
        if not value:
            return None
        match = re.search(r"\d+", value)
        if not match:
            return None
        number = int(match.group())
        return number if 0 < number <= 20_000 else None

    def _set_alt_text(self, index: int, value: str, *, overwrite: bool = True) -> None:
        normalized = self._normalize_text(value)
        if not normalized:
            return
        if overwrite or not self.candidates[index].alt_text:
            self.candidates[index].alt_text = normalized

    @staticmethod
    def _normalize_text(value: str | None) -> str | None:
        if not value:
            return None
        normalized = re.sub(r"\s+", " ", value).strip()
        return normalized[:500] or None


def extract_source_media(
    *,
    source_id: str,
    base_url: str,
    html: str,
    max_assets: int,
) -> list[SourceMedia]:
    parser = _ArticleMediaParser(base_url, max_assets)
    parser.feed(html)
    return [
        SourceMedia(
            id=f"{source_id}_media_{index}",
            source_id=source_id,
            url=candidate.url,
            kind=candidate.kind,
            alt_text=candidate.alt_text,
            width=candidate.width,
            height=candidate.height,
        )
        for index, candidate in enumerate(parser.candidates, start=1)
    ]
