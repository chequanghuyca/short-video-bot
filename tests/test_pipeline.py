from typing import Any

from app.config import Settings
from app.models import GenerationUsage, PromptPackageRequest
from app.services.extractor import ArticleExtractor
from app.services.openrouter import ValidatedToolResult
from app.services.pipeline import PromptGenerationPipeline
from tests.factories import make_evidence, make_video_brief


class FakeFetcher:
    def __init__(self) -> None:
        self.extractor = ArticleExtractor(30_000)

    async def fetch(self, source_id: str, url: str) -> Any:
        raise AssertionError("fetch should not be called for manual-only request")

    def from_manual_text(self, source_id: str, text: str):  # type: ignore[no-untyped-def]
        return self.extractor.from_manual_text(source_id, text)

    async def close(self) -> None:
        return None


class FakeOpenRouter:
    def __init__(self) -> None:
        self.calls: list[str] = []
        self.call_arguments: list[dict[str, Any]] = []

    async def call_validated_tool(self, **kwargs):  # type: ignore[no-untyped-def]
        self.calls.append(kwargs["tool_name"])
        self.call_arguments.append(kwargs)
        if kwargs["tool_name"] == "submit_evidence_package":
            return ValidatedToolResult(
                value=make_evidence(),
                generation_id="gen_evidence",
                usage=GenerationUsage(total_tokens=100),
            )
        return ValidatedToolResult(
            value=make_video_brief(),
            generation_id="gen_brief",
            usage=GenerationUsage(total_tokens=200),
        )

    async def close(self) -> None:
        return None


async def test_pipeline_generates_a_complete_package() -> None:
    openrouter = FakeOpenRouter()
    pipeline = PromptGenerationPipeline(
        Settings(openrouter_api_key="test-key"),
        FakeFetcher(),  # type: ignore[arg-type]
        openrouter,  # type: ignore[arg-type]
    )
    request = PromptPackageRequest(
        manual_text=(
            "Sản phẩm thử nghiệm được công bố trong tháng này. "
            "Nguồn cung cấp thêm bối cảnh đủ dài để hệ thống xử lý. "
        )
        * 3
    )

    response = await pipeline.generate(request, openrouter_api_key="request-key")

    assert response.status == "ready"
    assert response.id.startswith("pkg_")
    assert response.usage.total_tokens == 300
    assert response.claims[0].id == "claim_1"
    assert "master.mp4" in response.codex_prompt
    assert openrouter.calls == ["submit_evidence_package", "submit_video_brief"]
    assert all(call["api_key"] == "request-key" for call in openrouter.call_arguments)
    creative_system_prompt = openrouter.call_arguments[1]["messages"][0]["content"]
    assert "không mở bằng màn hình đen" in creative_system_prompt
    assert "Không đề xuất slide tĩnh" in creative_system_prompt
    assert "CTA tối đa bốn giây" in creative_system_prompt
    assert "source-first" in creative_system_prompt
    assert "tối đa hai họ transition" in creative_system_prompt
    assert "vị trí chủ thể" in creative_system_prompt


def test_sanitize_video_brief_uses_actual_timeline_end_when_model_is_inconsistent() -> None:
    brief = make_video_brief(duration=75).model_copy(update={"target_duration_seconds": 55})
    request = PromptPackageRequest(
        manual_text="Nội dung hợp lệ " * 20,
        duration_seconds=55,
    )

    sanitized, warnings = PromptGenerationPipeline._sanitize_video_brief(
        brief,
        request,
        {"claim_1"},
    )

    assert sanitized.target_duration_seconds == 55
    assert sanitized.scenes[-1].end_seconds == 55
    assert sanitized.scenes[-1].start_seconds < sanitized.scenes[-1].end_seconds
    assert "đã scale scene timing" in warnings[0]


def test_sanitize_video_brief_removes_unknown_media_ids() -> None:
    brief = make_video_brief()
    scenes = [
        scene.model_copy(update={"preferred_media_ids": ["source_1_media_1", "source_9_media_9"]})
        for scene in brief.scenes
    ]
    request = PromptPackageRequest(manual_text="Nội dung hợp lệ " * 20)

    sanitized, warnings = PromptGenerationPipeline._sanitize_video_brief(
        brief.model_copy(update={"scenes": scenes}),
        request,
        {"claim_1"},
        {"source_1_media_1"},
    )

    assert sanitized.scenes[0].preferred_media_ids == ["source_1_media_1"]
    assert any("media ID không tồn tại" in warning for warning in warnings)


def test_creative_pass_receives_source_media_inventory() -> None:
    html = """
    <html><head><title>Bài có người thật</title>
    <meta property="og:image" content="https://example.com/media/people.jpg">
    <meta property="og:image:alt" content="Hai nhân viên đang làm việc">
    </head><body><article><p>Nội dung bài viết đủ dài để tạo source document hợp lệ cho
    creative pass và kiểm tra media inventory được truyền vào prompt.</p></article></body></html>
    """
    document = ArticleExtractor(30_000).from_html(
        "source_1",
        "https://example.com/article",
        html,
    )
    request = PromptPackageRequest(
        manual_text="Nội dung hợp lệ " * 20,
        visual_asset_policy="photorealistic",
    )

    messages = PromptGenerationPipeline._creative_messages(
        request,
        make_evidence(),
        [document],
    )

    assert "preferred_media_ids" in messages[0]["content"]
    assert "documentary photorealism" in messages[0]["content"]
    assert "source_1_media_1" in messages[1]["content"]
    assert "Hai nhân viên đang làm việc" in messages[1]["content"]
