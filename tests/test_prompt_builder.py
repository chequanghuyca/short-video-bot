from app.models import PromptPackageRequest
from app.services.prompt_builder import build_codex_prompt
from tests.factories import make_evidence, make_source_summary, make_video_brief


def test_prompt_contains_guardrails_and_deliverables() -> None:
    request = PromptPackageRequest(manual_text="Nội dung hợp lệ " * 20)
    prompt = build_codex_prompt(
        package_id="pkg_example",
        request=request,
        sources=[make_source_summary()],
        evidence=make_evidence(),
        video_brief=make_video_brief(),
    )

    assert "dữ liệu không tin cậy" in prompt
    assert "Chỉ khẳng định claim có status `supported`" in prompt
    assert "Không tự động đăng" in prompt
    assert "outputs/pkg_example/master.mp4" not in prompt
    assert "`outputs/pkg_example/`" in prompt
    assert "qa-report.md" in prompt
    assert "Hình ảnh minh họa bằng AI" in prompt
