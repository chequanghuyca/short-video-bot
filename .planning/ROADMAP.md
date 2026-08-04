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

## Phase 5 — Short Video Studio and template presets

**Status:** Complete

**Goal:** Người vận hành chỉ cần mở HTML, nhập key và nguồn để nhận prompt Codex chất lượng cao.

**Deliverables:**
- Studio responsive tại `/` với form, trạng thái pipeline, warnings, copy và download.
- OpenRouter key theo request, fallback về `.env`, không persist hoặc log.
- Public config endpoint không lộ secret.
- Preset `news_media_showcase` và prompt v2.1 có HTML renderer contract.
- Regression test cho API, model, key forwarding, pipeline và preset prompt.

**Requirements:** API-05, LLM-07, OUT-07, QLTY-07

## Phase 6 — Source media and human-first visuals

**Status:** Complete

**Goal:** Dùng ảnh thật của nguồn khi có quyền và tạo visual người thật chân thật thay vì
infographic trừu tượng không liên quan.

**Deliverables:**
- Module media discovery cho `og:image`, responsive/lazy image, alt text, caption và dimensions.
- SSRF validation cho mọi media origin trước khi đưa vào package.
- `media_assets` trong source schema và `preferred_media_ids` trong scene schema.
- Visual policy source-first, photorealistic human-first và original graphics.
- Rights confirmation trong Studio cùng prompt guardrail chống giả mạo người/sự kiện thật.
- Test media parser, unsafe media URL, prompt policy, sanitizer và responsive UI.

**Requirements:** SRC-06, OUT-08, QLTY-08

## Phase 7 — Audio delivery and motion continuity contract

**Status:** Complete

**Goal:** Không giao video im lặng/music-only như bản hoàn chỉnh và giữ template/motion ổn
định qua các shot thay vì chuyển cảnh nhảy ngẫu nhiên.

**Deliverables:**
- Voice/audio preflight trước full render, audio stems và acceptance gate bằng
  `ffprobe`/`silencedetect`/spot-check.
- Production voice cho master; fallback voice chỉ dùng cho `review-draft.mp4` có nhãn DRAFT.
- Cinematic template khóa design system, bốn layout primitive và tối đa hai họ transition.
- Frame-based timeline, easing/overlap rules và transition-check preview cho các điểm nối.
- Regression tests cho contract v2.3 và creative-pass continuity instruction.

**Requirements:** OUT-09, QLTY-09

## Deferred

- Persistent async job queue.
- Database history and analytics.
- Authenticated source connectors.
- Model fallback matrix.
- Automated Codex handoff and social publishing.

---
*Roadmap created: 2026-07-31; source-media refactor completed: 2026-08-01*
