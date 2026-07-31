# Project State

## Project Reference

See: `.planning/PROJECT.md` (updated 2026-07-31)

**Core value:** Biến nguồn công khai thành prompt dựng video có căn cứ, nguyên bản và ổn định cho Codex.  
**Current focus:** MVP implemented; ready for operator testing with real content.

## Progress

| Phase | Status | Progress |
|-------|--------|----------|
| 1. API and secure source ingestion | Complete | 100% |
| 2. Evidence-to-Codex pipeline | Complete | 100% |
| 3. Verification and handoff | Complete | 100% |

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

## Verification Snapshot

- Ruff format: pass.
- Ruff lint: pass.
- Pytest: 18 passed.
- Python compileall: pass.
- Guide HTTP smoke: 200, `text/html; charset=utf-8`; anchors và liên kết nội bộ hợp lệ.
- Guide browser QA: desktop 1280px và mobile 390px không tràn ngang; không có lỗi console.
- Field-guide QA: đủ 11 field theo schema, 11 chỉ dẫn “Khi nào xóa”, không còn token màu xanh cũ.
- Public source extraction: `https://example.com/` extracted successfully.
- Uvicorn smoke: health 200, docs 200, OpenAPI 200; readiness 503 khi ép key rỗng.
- Live OpenRouter E2E: pass với 2 claims, 6 scenes, Codex prompt 10.519 ký tự.
- `.env` permission: `600`.

## Remaining Risks

- Free endpoint có latency cao và có thể rate-limit; chưa có fallback model.
- Website JavaScript-only có thể cần manual text hoặc connector chính thức.
- Production cần egress firewall/proxy để bổ sung chống DNS rebinding.
- Cần người vận hành duyệt nội dung nhạy cảm trước publish.

## Recommended Next Action

Chạy API local, thử 10-30 bộ nguồn thật qua Swagger, ghi nhận chất lượng claims/prompt trước khi thêm queue, database hoặc tự động hóa Codex.

---
*Last updated: 2026-08-01 after request-field documentation and earth-tone UI update*
