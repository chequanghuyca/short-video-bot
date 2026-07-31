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

    async def call_validated_tool(self, **kwargs):  # type: ignore[no-untyped-def]
        self.calls.append(kwargs["tool_name"])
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

    response = await pipeline.generate(request)

    assert response.status == "ready"
    assert response.id.startswith("pkg_")
    assert response.usage.total_tokens == 300
    assert response.claims[0].id == "claim_1"
    assert "master.mp4" in response.codex_prompt
    assert openrouter.calls == ["submit_evidence_package", "submit_video_brief"]
