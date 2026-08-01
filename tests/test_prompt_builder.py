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
    assert "CINEMATIC EDITORIAL EXPLAINER" in prompt
    assert "tuyệt đối không render mỗi scene thành một slide" in prompt
    assert "_render/hook-preview.mp4" in prompt
    assert "Không dùng macOS `say`" in prompt
    assert '"transition_to_next"' in prompt
    assert "asset-manifest.json" in prompt


def test_prompt_calculates_shot_density_from_requested_duration() -> None:
    request = PromptPackageRequest(
        manual_text="Nội dung hợp lệ " * 20,
        duration_seconds=60,
    )
    prompt = build_codex_prompt(
        package_id="pkg_example",
        request=request,
        sources=[make_source_summary()],
        evidence=make_evidence(),
        video_brief=make_video_brief(duration=60),
    )

    assert "khoảng 20-27 shot" in prompt
    assert "Thời lượng mục tiêu: 60 giây" in prompt
