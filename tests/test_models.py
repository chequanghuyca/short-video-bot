import pytest
from pydantic import ValidationError

from app.models import Claim, ClaimStatus, PromptPackageRequest


def test_request_requires_a_source() -> None:
    with pytest.raises(ValidationError, match="at least one URL or manual_text"):
        PromptPackageRequest(urls=[])


def test_request_accepts_manual_text() -> None:
    request = PromptPackageRequest(manual_text="Nội dung hợp lệ " * 20)
    assert request.manual_text is not None
    assert request.duration_seconds == 55
    assert "không đọc kiểu bản tin" in request.brand.voice_style


def test_request_rejects_duplicate_urls_after_normalization() -> None:
    with pytest.raises(ValidationError, match="urls must be unique"):
        PromptPackageRequest(
            urls=["https://example.com", "https://example.com/"],
        )


def test_supported_claim_requires_evidence() -> None:
    with pytest.raises(ValidationError, match="source_ids"):
        Claim(
            id="claim_1",
            text="Một claim không có nguồn.",
            status=ClaimStatus.SUPPORTED,
        )
