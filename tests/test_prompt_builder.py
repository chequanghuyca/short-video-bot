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


def test_news_media_showcase_prompt_uses_html_renderer_contract() -> None:
    request = PromptPackageRequest(
        manual_text="Nội dung hợp lệ " * 20,
        duration_seconds=55,
        template_preset="news_media_showcase",
    )
    prompt = build_codex_prompt(
        package_id="pkg_news",
        request=request,
        sources=[make_source_summary()],
        evidence=make_evidence(),
        video_brief=make_video_brief(),
    )

    assert "TEMPLATE PRESET ĐÃ CHỌN: `news_media_showcase`" in prompt
    assert "NEWS MEDIA SHOWCASE — CARD BÁO CHÍ CÓ CHIỀU SÂU" in prompt
    assert "HTML/CSS/JavaScript tự chứa" in prompt
    assert "`_render/index.html`" in prompt
    assert "khoảng 12-17 shot" in prompt


def test_source_first_prompt_exposes_media_but_blocks_unconfirmed_reuse() -> None:
    request = PromptPackageRequest(
        manual_text="Nội dung hợp lệ " * 20,
        visual_asset_policy="source_first",
        source_media_rights_confirmed=False,
    )
    prompt = build_codex_prompt(
        package_id="pkg_source_media",
        request=request,
        sources=[make_source_summary(with_media=True)],
        evidence=make_evidence(),
        video_brief=make_video_brief(),
    )

    assert "source_1_media_1" in prompt
    assert "SOURCE-FIRST, PHOTOREALISTIC FALLBACK" in prompt
    assert "CHƯA xác nhận quyền dùng media nguồn" in prompt
    assert "Không đưa trực tiếp" in prompt
    assert "node network" in prompt
    assert "HTML/CSS/Pillow chỉ dùng để layout" in prompt
    assert "human medium shot" in prompt


def test_confirmed_source_media_prompt_prioritizes_real_images() -> None:
    request = PromptPackageRequest(
        manual_text="Nội dung hợp lệ " * 20,
        visual_asset_policy="source_first",
        source_media_rights_confirmed=True,
    )
    prompt = build_codex_prompt(
        package_id="pkg_source_media",
        request=request,
        sources=[make_source_summary(with_media=True)],
        evidence=make_evidence(),
        video_brief=make_video_brief(),
    )

    assert "đã xác nhận có quyền dùng media nguồn" in prompt
    assert "Ưu tiên `source_image`" in prompt
    assert "`user_confirmed`" in prompt
    assert "hash file" in prompt
