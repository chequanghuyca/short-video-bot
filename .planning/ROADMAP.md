# Roadmap: Short Video Bot MVP

## Phase 1 — API and secure source ingestion

**Status:** Complete

**Goal:** Người vận hành gửi nguồn qua Swagger và nhận nội dung đã trích xuất an toàn.

**Deliverables:**
- FastAPI application, settings và OpenAPI metadata.
- Request/response schemas.
- SSRF-aware URL validator, redirect checks và bounded downloader.
- HTML extraction và manual-text fallback.

**Requirements:** API-01..04, SRC-01..05

## Phase 2 — Evidence-to-Codex pipeline

**Status:** Complete

**Goal:** Chuyển nội dung sạch thành evidence package, creative brief và Codex prompt có guardrail.

**Deliverables:**
- OpenRouter client với forced tool calling, retry và Pydantic validation.
- Evidence extraction pass.
- Creative video-brief pass.
- Deterministic Codex prompt builder.
- FastAPI orchestration và error mapping.

**Requirements:** LLM-01..06, OUT-01..04

## Phase 3 — Verification and handoff

**Status:** Complete

**Goal:** MVP chạy được local, có test và tài liệu vận hành đầy đủ.

**Deliverables:**
- Unit/API tests không phụ thuộc network hoặc API key thật.
- Formatting/lint/type-oriented checks phù hợp.
- Smoke test health, readiness và Swagger.
- README, `.env.example` và implementation summary.
- Trang hướng dẫn responsive `/huong-dan.html` cho toàn bộ luồng vận hành.

**Requirements:** QLTY-01..05

## Phase 4 — Cinematic production prompt v2

**Status:** Complete

**Goal:** Prompt đầu ra tạo video có hình ảnh, chuyển động và giọng đọc đạt chuẩn production thay
vì slideshow có voice-over.

**Deliverables:**
- Creative-pass instruction ưu tiên narrative arc, khẩu ngữ và visual continuity.
- Deterministic prompt v2 với shot-density, shot schema và cinematic editorial style bible.
- Hook preview gate, asset manifest, voice/audio QA và visual-motion QA.
- Mặc định 55 giây; tài liệu Swagger/Codex và regression tests được cập nhật.

**Requirements:** OUT-05..06, QLTY-06

## Deferred

- Persistent async job queue.
- Database history and analytics.
- Authenticated source connectors.
- Model fallback matrix.
- Automated Codex handoff and social publishing.

---
*Roadmap created: 2026-07-31; prompt v2 completed: 2026-08-01*
