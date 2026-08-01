# Project State

## Project Reference

See: `.planning/PROJECT.md` (updated 2026-07-31)

**Core value:** Biến nguồn công khai thành prompt dựng video có căn cứ, nguyên bản và ổn định cho Codex.  
**Current focus:** Cinematic production prompt v2 implemented and regression-tested.

## Progress

| Phase | Status | Progress |
|-------|--------|----------|
| 1. API and secure source ingestion | Complete | 100% |
| 2. Evidence-to-Codex pipeline | Complete | 100% |
| 3. Verification and handoff | Complete | 100% |
| 4. Cinematic production prompt v2 | Complete | 100% |

## Delivered Behavior

- `POST /v1/prompt-packages` nhận 1-3 URL hoặc manual text.
- Nguồn được kiểm tra SSRF, redirect, content type, timeout và kích thước.
- Hai LLM pass tạo evidence package rồi video brief.
- Claim thiếu source/evidence bị schema từ chối; tham chiếu không tồn tại bị loại.
- Prompt Codex deterministic chứa production spec, rights/AI guardrail và artifact list.
- `/health`, `/ready`, `/docs`, `/redoc`, `/openapi.json` hoạt động.
- `/huong-dan.html` hướng dẫn cấu hình, Swagger, request/response, Codex và xử lý lỗi.
- Phần request giải thích từng field, giới hạn, mặc định và khi nào nên xóa; giao diện dùng bảng màu hành Thổ.
- `APP_API_KEY` bảo vệ endpoint generate khi được cấu hình.
- Creative pass yêu cầu câu hỏi trung tâm, narrative arc, voice-over khẩu ngữ, chuyển động camera
  và transition có quan hệ; không đề xuất slide tĩnh.
- `codex_prompt` v2 yêu cầu shot-level storyboard, hook preview 6-8 giây, asset manifest, voice/audio
  QA và visual-motion QA trước master.
- Thời lượng mặc định đổi từ 75 xuống 55 giây; request vẫn hỗ trợ 30-180 giây.

## Verification Snapshot

- Ruff format: pass.
- Ruff lint: pass.
- Pytest/prompt v2 regression suite: 20 passed.
- Python compileall: pass.
- Guide HTTP smoke: 200, `text/html; charset=utf-8`; anchors và liên kết nội bộ hợp lệ.
- Guide browser QA: desktop 1280px và mobile 390px không tràn ngang; không có lỗi console.
- Field-guide QA: đủ 11 field theo schema, 11 chỉ dẫn “Khi nào xóa”, không còn token màu xanh cũ.
- Production run `pkg_af2ffc7558c5`: video 75 giây, 1080x1920, H.264/AAC và 7 artifact bắt buộc đã tạo.
- Public source extraction: `https://example.com/` extracted successfully.
- Uvicorn smoke: health 200, docs 200, OpenAPI 200; readiness 503 khi ép key rỗng.
- Live OpenRouter/Nemotron prompt v2 E2E: pass với 4 claims, 7 scenes, prompt 17.306 ký tự;
  `prompt_version=2.0`, cinematic contract và hook-preview gate đều hiện diện.
- `.env` permission: `600`.

## Remaining Risks

- Free endpoint có latency cao và có thể rate-limit; chưa có fallback model.
- Website JavaScript-only có thể cần manual text hoặc connector chính thức.
- Production cần egress firewall/proxy để bổ sung chống DNS rebinding.
- Cần người vận hành duyệt nội dung nhạy cảm trước publish.

## Recommended Next Action

Sinh lại package từ nguồn thử nghiệm, chạy `codex_prompt` v2 bằng GPT-5.6 Sol/High và duyệt riêng
hook preview trước khi dùng tài nguyên để render toàn bộ master.

---
*Last updated: 2026-08-01 after cinematic prompt v2 implementation*
