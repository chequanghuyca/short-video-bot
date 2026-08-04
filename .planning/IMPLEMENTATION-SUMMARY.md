# Implementation Summary — Short Video Bot MVP

**Completed:** 2026-07-31
**Location:** `/Volumes/SSD/short-video-bot`
**Git:** Không khởi tạo, không commit, không push.

## Files Changed

### Application

- `app/main.py`: app factory, lifespan, middleware, exception mapping.
- `app/api.py`: health, readiness, static operator guide và Swagger-authenticated generate endpoint.
- `app/static/huong-dan.html`: hướng dẫn vận hành self-contained, responsive, có trạng thái dịch vụ và nút sao chép.
- `app/config.py`: environment settings và secret handling.
- `app/models.py`: request, evidence, brief và response schemas.
- `app/services/fetcher.py`: bounded HTTP fetch và SSRF checks.
- `app/services/extractor.py`: HTML metadata/main-content extraction.
- `app/services/openrouter.py`: OpenRouter function calling, retry và validation.
- `app/services/pipeline.py`: source → evidence → brief → prompt orchestration.
- `app/services/prompt_builder.py`: deterministic Vietnamese Codex prompt.

### Project and Operations

- `pyproject.toml`: dependencies, Ruff/Pytest config và đóng gói static HTML.
- `.env.example`: documented configuration without secrets.
- `.gitignore`: excludes `.env`, venv, cache và generated outputs.
- `README.md`: setup, Swagger, curl, config, security và production caveats.
- `.planning/*`: project scope, requirements, roadmap, state và handoff.

### Tests

- `tests/test_models.py`: request/claim validation.
- `tests/test_fetcher.py`: URL security, redirect, size và extraction.
- `tests/test_openrouter.py`: tool parsing và repair retry.
- `tests/test_prompt_builder.py`: Codex guardrails/deliverables.
- `tests/test_pipeline.py`: full mocked two-pass pipeline.
- `tests/test_api.py`: health, docs, operator guide, auth và generate response.

## Screens / API Surfaces

- Swagger UI: `/docs`.
- ReDoc: `/redoc`.
- OpenAPI JSON: `/openapi.json`.
- Operations: `GET /health`, `GET /ready`.
- Main feature: `POST /v1/prompt-packages`.
- Operator guide: `/huong-dan.html`.

## Behavior and Feature Changes

- Một request có thể kết hợp URL công khai và manual text.
- Partial source failure trả warning nếu còn ít nhất một nguồn hợp lệ.
- Evidence và creative generation tách thành hai model calls.
- Function schema bắt buộc mỗi claim có `source_ids` và `evidence`.
- Scene chỉ giữ supported claim IDs; timing được scale về duration request.
- Prompt yêu cầu Codex tạo MP4 cùng script/storyboard/subtitles/sources/platform copy/QA.
- Bot không render, không publish và không vượt auth/paywall trong MVP.
- Hướng dẫn trình bày đầy đủ luồng `.env` → chạy server → Swagger → đọc response → dùng `codex_prompt`, kèm lỗi thường gặp và checklist an toàn.
- Phần request mô tả từng field, giới hạn hợp lệ, giá trị mặc định và trường hợp có thể xóa/bỏ qua.
- UI hướng dẫn chuyển từ xanh lá sang bảng màu hành Thổ: nâu đất, vàng cát, cam đất và kem.

## Verification Commands

```bash
.venv/bin/ruff format --check app tests
.venv/bin/ruff check app tests
.venv/bin/pytest -q
.venv/bin/python -m compileall -q app tests
```

Kết quả cuối:

- 20 Python files already formatted.
- Ruff: all checks passed.
- Pytest: 18 passed.
- Compileall: passed.
- Guide HTTP smoke: passed (`200`, đúng content type, anchors/links hợp lệ).
- Browser QA: passed ở 1280x720 và 390x844; không horizontal overflow hoặc console error.

## Guide Update — 2026-08-01

- Screen: `/huong-dan.html`, mục “Ý nghĩa field và request mẫu”.
- Behavior: chỉ thay đổi tài liệu/UI; contract và xử lý API không đổi.
- Test API kiểm tra nội dung hướng dẫn field và màu chủ đạo hành Thổ.
- Verification: Ruff/compile pass, Pytest 18 passed, schema cross-check pass.
- Responsive QA: 1280x720 và 390x844, không tràn ngang, không lỗi console; field đổi từ 2 cột sang 1 cột trên mobile.

## Video Production Run — 2026-08-01

- Package: `pkg_af2ffc7558c5`.
- Output: `outputs/pkg_af2ffc7558c5/` với MP4, script, storyboard, SRT, sources, platform copy và QA report.
- Visual: 10 motion-graphic scene nguyên bản; không sử dụng media tải từ nguồn.
- Audio: voice hệ thống `Linh` tiếng Việt, AAC stereo 48 kHz; không clone giọng.
- Technical QA: 75 giây, 1080x1920, 30 fps, H.264/AAC, 2.250 frame, không có black frame dài.
- Content QA: scene claim IDs hợp lệ; loại diễn đạt không có evidence; không tự động publish.
- Chi tiết: `.planning/PRODUCTION-RUN-pkg_af2ffc7558c5.md`.
- Real HTML extraction: passed.
- Uvicorn/Swagger/OpenAPI smoke: passed.
- Live Nemotron/OpenRouter two-pass E2E: passed.

## Operational Notes

- `.env` được giữ ngoài Git và permission đã đổi thành `600`.
- Không in hoặc ghi OpenRouter secret vào log/artifact.
- Live E2E chỉ gửi nội dung công khai của `example.com`.

## Short Video Studio and Prompt v2.1 — 2026-08-01

- `app/static/huong-dan.html`: thay hướng dẫn Swagger bằng Studio tự chứa tại `/` và
  `/huong-dan.html`; hỗ trợ URL/manual text, preset, brand, platform, loading/error/result,
  warnings, copy prompt và download TXT/JSON.
- `app/api.py`, `app/models.py`: thêm `GET /v1/config`, header `X-OpenRouter-API-Key`,
  `TemplatePreset` và response `prompt_version=2.1`.
- `app/services/openrouter.py`, `app/services/pipeline.py`: key theo request được truyền qua hai
  model pass, fallback `.env`, không lưu hoặc mutate client dùng chung.
- `app/services/prompt_builder.py`: giữ cinematic mặc định và thêm `news_media_showcase` với card
  nhiều lớp, motion/safe-area rules và HTML/CSS/JavaScript renderer contract.
- `README.md`: luồng sử dụng Studio, header key và request preset mới.
- Không thêm dependency, không đổi architecture, không commit/push.

Verification:

```bash
.venv/bin/ruff format --check .
.venv/bin/ruff check .
.venv/bin/pytest -q
.venv/bin/python -m compileall -q app tests
```

- Ruff pass; 25 tests pass.
- Root, config, health và static Studio HTTP smoke pass.
- Browser QA desktop 1280x720 và mobile 390x844: không horizontal overflow, không console error.
- Client validation hiển thị lỗi rõ ràng khi chưa nhập OpenRouter key.

## Cinematic Prompt v2 — 2026-08-01

- `app/services/pipeline.py`: creative pass yêu cầu factual self-check, narrative arc, voice-over
  khẩu ngữ, subject/camera motion, transition continuity và CTA tối đa bốn giây; timing sanitizer
  dùng actual timeline end để xử lý brief không nhất quán.
- `app/services/prompt_builder.py`: prompt production v2 theo Cinematic Editorial Explainer; tự
  tính shot-density từ duration, bắt buộc shot schema, hook preview, visual motif, asset manifest,
  natural-voice gate và QA theo từng nhóm.
- `app/models.py`: thời lượng mặc định 55 giây, voice direction mặc định chi tiết hơn và
  `prompt_version=2.0`.
- `app/static/huong-dan.html`, `README.md`: cập nhật request mẫu, giải thích prompt v2 và cấu hình
  Codex GPT-5.6 Sol/High khuyến nghị.
- Tests: thêm regression cho prompt cinematic, shot-density, creative instruction và timeline
  sanitizer; Ruff, compileall và 20 test đều pass.
- Live OpenRouter/Nemotron smoke: pass với 4 claims, 7 scenes, prompt 17.306 ký tự;
  `prompt_version=2.0`, cinematic contract và hook-preview gate đều đúng.

## Source Media and Human-first Visual Refactor (Prompt v2.2) — 2026-08-01

- `app/services/media.py`: module mới trích `og:image`, img/lazy/srcset, alt, figcaption và
  dimensions; dedupe, bỏ icon/logo/tracking/tiny asset và giới hạn số media.
- `app/services/extractor.py`, `app/services/fetcher.py`: text extraction và media discovery tách
  biệt; mọi media origin được SSRF validation nhưng chưa tự download ảnh.
- `app/models.py`: thêm `SourceMedia`, `VisualAssetPolicy`, `media_assets`,
  `preferred_media_ids` và rights confirmation.
- `app/services/visual_policy.py`: asset decision order source-first → photoreal fallback;
  human-first camera contract, AI disclosure và guardrail không giả mạo người thật.
- `app/services/pipeline.py`: creative pass nhận media inventory, map media vào scene, sanitizer
  loại ID sai và trả warning khi thiếu ảnh/chưa xác nhận quyền.
- `app/services/prompt_builder.py`: loại contract ưu tiên illustration; storyboard hỗ trợ
  `source_image`/`generated_photoreal`, source media ID và rights basis.
- `app/static/huong-dan.html`: thêm lựa chọn Ảnh nguồn trước / Người thật chân thật / Đồ họa và
  checkbox xác nhận quyền dùng ảnh nguồn.
- Không thêm dependency, không commit/push.

Verification:

- Ruff format/lint pass; 32 tests pass; compileall pass.
- Browser QA desktop/mobile không horizontal overflow hoặc console error.
- Media parser, unsafe media origin, prompt rights policy và scene media sanitizer đều pass.

## Audio Delivery and Motion Continuity (Prompt v2.3) — 2026-08-04

- `app/services/prompt_builder.py`: bắt buộc voice/audio preflight trước full render, tách
  audio stems, duck music và verify stream/loudness/silence; không chấp nhận silent hoặc
  music-only video là deliverable hoàn chỉnh.
- `app/services/prompt_builder.py`: khóa Cinematic Editorial về design system, bốn layout
  primitive và tối đa hai họ transition; thêm frame-based timeline, easing, overlap và
  transition-check preview để ngăn motion nhảy.
- `app/services/pipeline.py`: creative brief phải giữ camera/subject continuity và không trộn
  nhiều họ transition ngẫu nhiên ngay từ LLM pass.
- `app/models.py`: nâng `prompt_version` lên `2.3`.
- `tests/test_prompt_builder.py`, `tests/test_pipeline.py`, `tests/test_models.py`,
  `tests/test_api.py`: regression cho audio gate, template lock, motion continuity và version.
- Screen/API route không đổi; hành vi thay đổi nằm trong `codex_prompt` trả về từ
  `POST /v1/prompt-packages`.
- Không thêm dependency, không đổi architecture, không commit/push.

Verification:

```bash
.venv/bin/ruff format --check app tests
.venv/bin/ruff check app tests
.venv/bin/pytest -q
.venv/bin/python -m compileall -q app tests
```

- Ruff format/lint pass; 34 tests pass; compileall pass.
