from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    field_validator,
    model_validator,
)


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Platform(str, Enum):
    YOUTUBE_SHORTS = "youtube_shorts"
    FACEBOOK_REELS = "facebook_reels"
    TIKTOK = "tiktok"


class TemplatePreset(str, Enum):
    CINEMATIC_EDITORIAL = "cinematic_editorial"
    NEWS_MEDIA_SHOWCASE = "news_media_showcase"


class VisualAssetPolicy(str, Enum):
    SOURCE_FIRST = "source_first"
    PHOTOREALISTIC = "photorealistic"
    ORIGINAL_GRAPHICS = "original_graphics"


class ClaimStatus(str, Enum):
    SUPPORTED = "supported"
    CONTRADICTED = "contradicted"
    UNVERIFIED = "unverified"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class BrandOptions(StrictModel):
    channel_name: str = Field(default="Kênh video", min_length=1, max_length=100)
    primary_color: str = Field(default="#FFD54A", pattern=r"^#[0-9A-Fa-f]{6}$")
    voice_style: str = Field(
        default=(
            "Giọng Việt Nam ấm, tự nhiên, nhịp kể chuyện hiện đại; "
            "nhấn vào tương phản và số liệu, không đọc kiểu bản tin đều đều"
        ),
        min_length=3,
        max_length=300,
    )


class PromptPackageRequest(StrictModel):
    urls: list[HttpUrl] = Field(default_factory=list, max_length=3)
    manual_text: str | None = Field(default=None, min_length=100, max_length=30_000)
    language: str = Field(default="vi-VN", min_length=2, max_length=20)
    platforms: list[Platform] = Field(
        default_factory=lambda: [
            Platform.YOUTUBE_SHORTS,
            Platform.FACEBOOK_REELS,
            Platform.TIKTOK,
        ],
        min_length=1,
        max_length=3,
    )
    duration_seconds: int = Field(default=55, ge=30, le=180)
    audience: str = Field(default="Người Việt Nam từ 18 đến 35 tuổi", min_length=3, max_length=300)
    tone: str = Field(default="Nhanh, dễ hiểu, đáng tin cậy", min_length=3, max_length=300)
    content_angle: str | None = Field(default=None, max_length=500)
    template_preset: TemplatePreset = TemplatePreset.CINEMATIC_EDITORIAL
    visual_asset_policy: VisualAssetPolicy = VisualAssetPolicy.SOURCE_FIRST
    source_media_rights_confirmed: bool = False
    brand: BrandOptions = Field(default_factory=BrandOptions)

    @field_validator("urls")
    @classmethod
    def urls_must_be_unique(cls, urls: list[HttpUrl]) -> list[HttpUrl]:
        normalized = [str(url) for url in urls]
        if len(normalized) != len(set(normalized)):
            raise ValueError("urls must be unique")
        return urls

    @field_validator("platforms")
    @classmethod
    def platforms_must_be_unique(cls, platforms: list[Platform]) -> list[Platform]:
        if len(platforms) != len(set(platforms)):
            raise ValueError("platforms must be unique")
        return platforms

    @model_validator(mode="after")
    def require_at_least_one_source(self) -> PromptPackageRequest:
        if not self.urls and not self.manual_text:
            raise ValueError("at least one URL or manual_text is required")
        return self


class SourceMedia(StrictModel):
    id: str = Field(pattern=r"^source_[0-9]+_media_[0-9]+$")
    source_id: str = Field(pattern=r"^source_[0-9]+$")
    url: HttpUrl
    kind: Literal["hero", "article_image"]
    alt_text: str | None = Field(default=None, max_length=500)
    width: int | None = Field(default=None, ge=1, le=20_000)
    height: int | None = Field(default=None, ge=1, le=20_000)
    rights_status: Literal["unknown"] = "unknown"


class SourceDocument(StrictModel):
    id: str = Field(pattern=r"^source_[0-9]+$")
    url: str | None = None
    title: str = Field(min_length=1, max_length=500)
    author: str | None = Field(default=None, max_length=300)
    published_at: str | None = Field(default=None, max_length=100)
    fetched_at: str
    content: str = Field(min_length=50)
    content_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    media_assets: list[SourceMedia] = Field(default_factory=list, max_length=20)


class SourceSummary(StrictModel):
    id: str
    url: str | None = None
    title: str
    author: str | None = None
    published_at: str | None = None
    fetched_at: str
    content_chars: int = Field(ge=0)
    content_sha256: str
    excerpt: str = Field(max_length=600)
    media_assets: list[SourceMedia] = Field(default_factory=list, max_length=20)


class EvidenceItem(StrictModel):
    source_id: str = Field(pattern=r"^source_[0-9]+$")
    excerpt: str = Field(min_length=1, max_length=600)


class Claim(StrictModel):
    id: str = Field(pattern=r"^claim_[0-9]+$")
    text: str = Field(min_length=3, max_length=1_000)
    status: ClaimStatus
    source_ids: list[str] = Field(min_length=1, max_length=10)
    evidence: list[EvidenceItem] = Field(min_length=1, max_length=10)
    risk_level: RiskLevel = RiskLevel.LOW
    human_review_reason: str | None = Field(default=None, max_length=500)


class EvidencePackage(StrictModel):
    topic_summary: str = Field(min_length=10, max_length=2_000)
    claims: list[Claim] = Field(min_length=1, max_length=40)
    contradictions: list[str] = Field(default_factory=list, max_length=20)
    warnings: list[str] = Field(default_factory=list, max_length=30)
    requires_human_review: bool = False

    @model_validator(mode="after")
    def high_risk_requires_review(self) -> EvidencePackage:
        if any(claim.risk_level == RiskLevel.HIGH for claim in self.claims):
            self.requires_human_review = True
        return self


class HookCandidate(StrictModel):
    text: str = Field(min_length=3, max_length=300)
    score: int = Field(ge=0, le=100)
    reason: str = Field(min_length=3, max_length=500)


class Scene(StrictModel):
    index: int = Field(ge=1, le=100)
    start_seconds: float = Field(ge=0, le=180)
    end_seconds: float = Field(gt=0, le=180)
    purpose: str = Field(min_length=3, max_length=300)
    voice_over: str = Field(min_length=1, max_length=2_000)
    on_screen_text: str = Field(default="", max_length=500)
    visual_direction: str = Field(min_length=3, max_length=1_000)
    claim_ids: list[str] = Field(default_factory=list, max_length=10)
    preferred_media_ids: list[str] = Field(default_factory=list, max_length=8)

    @model_validator(mode="after")
    def end_must_follow_start(self) -> Scene:
        if self.end_seconds <= self.start_seconds:
            raise ValueError("end_seconds must be greater than start_seconds")
        return self


class VideoBrief(StrictModel):
    working_title: str = Field(min_length=3, max_length=300)
    editorial_angle: str = Field(min_length=10, max_length=1_000)
    hook_candidates: list[HookCandidate] = Field(min_length=3, max_length=3)
    selected_hook: str = Field(min_length=3, max_length=300)
    target_duration_seconds: int = Field(ge=30, le=180)
    scenes: list[Scene] = Field(min_length=3, max_length=40)
    cta: str = Field(min_length=3, max_length=300)
    visual_style: str = Field(min_length=10, max_length=1_000)
    platform_notes: dict[str, str] = Field(default_factory=dict)

    @field_validator("scenes")
    @classmethod
    def scene_indexes_must_be_unique(cls, scenes: list[Scene]) -> list[Scene]:
        indexes = [scene.index for scene in scenes]
        if len(indexes) != len(set(indexes)):
            raise ValueError("scene indexes must be unique")
        return scenes


class GenerationUsage(StrictModel):
    prompt_tokens: int = Field(default=0, ge=0)
    completion_tokens: int = Field(default=0, ge=0)
    total_tokens: int = Field(default=0, ge=0)
    cost: float | None = Field(default=None, ge=0)


class PromptPackageResponse(StrictModel):
    id: str
    status: Literal["ready"] = "ready"
    schema_version: str = "1.0"
    prompt_version: str = "2.3"
    model: str
    template_preset: TemplatePreset
    visual_asset_policy: VisualAssetPolicy
    sources: list[SourceSummary]
    claims: list[Claim]
    contradictions: list[str]
    editorial_angle: str
    video_brief: VideoBrief
    codex_prompt: str
    warnings: list[str]
    requires_human_review: bool
    usage: GenerationUsage


class HealthResponse(StrictModel):
    status: Literal["ok"] = "ok"
    version: str
    environment: str


class ReadinessResponse(StrictModel):
    status: Literal["ready", "not_ready"]
    openrouter_configured: bool
    model: str


class AppConfigResponse(StrictModel):
    model: str
    server_openrouter_key_configured: bool
    app_auth_enabled: bool
    max_urls: int
    max_source_chars: int
    max_total_source_chars: int
    max_media_assets_per_source: int
    template_presets: list[TemplatePreset]
    visual_asset_policies: list[VisualAssetPolicy]


class ToolCallResult(StrictModel):
    payload: dict[str, object]
    generation_id: str | None = None
    usage: GenerationUsage = Field(default_factory=GenerationUsage)
