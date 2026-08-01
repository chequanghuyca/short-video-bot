from datetime import datetime, timezone

from app.models import (
    Claim,
    ClaimStatus,
    EvidenceItem,
    EvidencePackage,
    GenerationUsage,
    HookCandidate,
    PromptPackageRequest,
    PromptPackageResponse,
    Scene,
    SourceMedia,
    SourceSummary,
    VideoBrief,
)


def make_evidence() -> EvidencePackage:
    return EvidencePackage(
        topic_summary="Một sự kiện công nghệ được mô tả trong nguồn công khai.",
        claims=[
            Claim(
                id="claim_1",
                text="Sản phẩm thử nghiệm được công bố trong tháng này.",
                status=ClaimStatus.SUPPORTED,
                source_ids=["source_1"],
                evidence=[
                    EvidenceItem(
                        source_id="source_1",
                        excerpt="Sản phẩm thử nghiệm được công bố trong tháng này.",
                    )
                ],
            )
        ],
    )


def make_video_brief(duration: int = 55) -> VideoBrief:
    hook_end = min(5.0, duration * 0.1)
    cta_start = duration - 4.0
    hooks: list[HookCandidate] = [
        HookCandidate(text="Điều gì vừa được công bố?", score=90, reason="Trực tiếp"),
        HookCandidate(text="Một thay đổi đáng chú ý", score=80, reason="Gợi tò mò"),
        HookCandidate(text="Đây là điều bạn cần biết", score=70, reason="Dễ hiểu"),
    ]
    return VideoBrief(
        working_title="Một công bố công nghệ mới",
        editorial_angle="Giải thích ý nghĩa thực tế thay vì chỉ đọc lại thông báo.",
        hook_candidates=hooks,
        selected_hook=hooks[0].text,
        target_duration_seconds=duration,
        scenes=[
            Scene(
                index=1,
                start_seconds=0,
                end_seconds=hook_end,
                purpose="Hook",
                voice_over="Điều gì vừa được công bố?",
                on_screen_text="Công bố mới",
                visual_direction="Đồ họa nguyên bản mở đầu.",
                claim_ids=[],
            ),
            Scene(
                index=2,
                start_seconds=hook_end,
                end_seconds=cta_start,
                purpose="Giải thích",
                voice_over="Nguồn cho biết sản phẩm thử nghiệm được công bố trong tháng này.",
                on_screen_text="Sản phẩm thử nghiệm",
                visual_direction="Timeline và icon nguyên bản.",
                claim_ids=["claim_1"],
            ),
            Scene(
                index=3,
                start_seconds=cta_start,
                end_seconds=duration,
                purpose="Kết luận",
                voice_over="Bạn đánh giá thay đổi này thế nào?",
                on_screen_text="Ý kiến của bạn?",
                visual_direction="CTA tối giản theo màu thương hiệu.",
                claim_ids=[],
            ),
        ],
        cta="Bạn đánh giá thay đổi này thế nào?",
        visual_style="Đồ họa editorial hiện đại, tương phản cao và dễ đọc trên mobile.",
        platform_notes={"youtube_shorts": "Không dùng watermark."},
    )


def make_source_summary(*, with_media: bool = False) -> SourceSummary:
    media_assets = (
        [
            SourceMedia(
                id="source_1_media_1",
                source_id="source_1",
                url="https://example.com/media/people.jpg",
                kind="hero",
                alt_text="Hai nhân viên đang trao đổi tại hiện trường.",
                width=1600,
                height=900,
            )
        ]
        if with_media
        else []
    )
    return SourceSummary(
        id="source_1",
        url="https://example.com/article",
        title="Example article",
        fetched_at=datetime.now(timezone.utc).isoformat(),
        content_chars=200,
        content_sha256="a" * 64,
        excerpt="Sản phẩm thử nghiệm được công bố trong tháng này.",
        media_assets=media_assets,
    )


def make_response() -> PromptPackageResponse:
    request = PromptPackageRequest(
        manual_text="Nội dung mẫu đủ dài để request vượt qua validation. " * 4
    )
    evidence = make_evidence()
    brief = make_video_brief()
    from app.services.prompt_builder import build_codex_prompt

    source = make_source_summary()
    return PromptPackageResponse(
        id="pkg_test123456",
        model="nvidia/nemotron-3-ultra-550b-a55b:free",
        template_preset=request.template_preset,
        visual_asset_policy=request.visual_asset_policy,
        sources=[source],
        claims=evidence.claims,
        contradictions=[],
        editorial_angle=brief.editorial_angle,
        video_brief=brief,
        codex_prompt=build_codex_prompt(
            package_id="pkg_test123456",
            request=request,
            sources=[source],
            evidence=evidence,
            video_brief=brief,
        ),
        warnings=[],
        requires_human_review=False,
        usage=GenerationUsage(),
    )
