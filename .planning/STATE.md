# Project State

## Project Reference

See: `.planning/PROJECT.md` (updated 2026-07-31)

**Core value:** Biến nguồn công khai thành prompt dựng video có căn cứ, nguyên bản và ổn định cho Codex.  
**Current focus:** Audio delivery and motion continuity contract v2.3 implemented and tested.

## Progress

| Phase | Status | Progress |
|-------|--------|----------|
| 1. API and secure source ingestion | Complete | 100% |
| 2. Evidence-to-Codex pipeline | Complete | 100% |
| 3. Verification and handoff | Complete | 100% |
| 4. Cinematic production prompt v2 | Complete | 100% |
| 5. Short Video Studio and prompt presets v2.1 | Complete | 100% |
| 6. Source media and human-first prompt v2.2 | Complete | 100% |
| 7. Audio delivery and motion continuity prompt v2.3 | Complete | 100% |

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
- `/` và `/huong-dan.html` mở Short Video Studio; người dùng nhập nguồn, key, preset và nhận
  prompt với loading/error/result state, copy và download.
- `GET /v1/config` công khai model/limit/capability nhưng không trả secret.
- Header `X-OpenRouter-API-Key` override key `.env` trong đúng request, không mutate shared state.
- Preset `news_media_showcase` tạo card báo chí motion, HTML/CSS/JS renderer contract và prompt
  version `2.1`; preset cinematic cũ vẫn là mặc định API.
- Article extractor giữ tối đa 12 `media_assets` gồm hero/article image, alt/caption/dimensions;
  fetcher kiểm tra public origin trước khi media đi vào source package.
- Scene có `preferred_media_ids`; sanitizer loại ID không tồn tại trước khi tạo prompt.
- Studio mặc định `source_first`, có lựa chọn photorealistic human-first/graphics và checkbox xác
  nhận quyền dùng ảnh nguồn.
- Prompt cấm generic infographic làm key visual khi story cần người thật; generated photoreal bắt
  buộc dùng image tool cho bitmap và gắn AI disclosure, không giả mạo người có tên.
- Prompt v2.3 preflight voice/audio trước full render; master bắt buộc có production voice.
- Khi chưa có production voice, chỉ được giao `review-draft.mp4` có fallback voice và
  nhãn DRAFT; không giao silent/music-only video như kết quả hoàn chỉnh.
- Cinematic preset giữ design system xuyên suốt, bốn layout primitive, tối đa hai họ
  transition và frame-based timeline có easing/overlap nhất quán.

## Verification Snapshot

- Ruff format: pass.
- Ruff lint: pass.
- Pytest/prompt v2.3 regression suite: 34 passed.
- Python compileall: pass.
- Guide HTTP smoke: 200, `text/html; charset=utf-8`; anchors và liên kết nội bộ hợp lệ.
- Guide browser QA: desktop 1280px và mobile 390px không tràn ngang; không có lỗi console.
- Field-guide QA: đủ 11 field theo schema, 11 chỉ dẫn “Khi nào xóa”, không còn token màu xanh cũ.
- Production run `pkg_af2ffc7558c5`: video 75 giây, 1080x1920, H.264/AAC và 7 artifact bắt buộc đã tạo.
- Production run `pkg_996c171218f2`: hook preview và full visual 55 giây đã qua technical/visual QA;
  `master.mp4` đang bị chặn đúng quality gate do thiếu voice Vbee HN–Ngọc Huyền đã xác thực.
- Public source extraction: `https://example.com/` extracted successfully.
- Uvicorn smoke: health 200, docs 200, OpenAPI 200; readiness 503 khi ép key rỗng.
- Live OpenRouter/Nemotron prompt v2 E2E: pass với 4 claims, 7 scenes, prompt 17.306 ký tự;
  `prompt_version=2.0`, cinematic contract và hook-preview gate đều hiện diện.
- Studio HTTP/browser QA: root/config 200; desktop 1280x720 và mobile 390x844 không tràn ngang,
  không có console error; client validation chặn request thiếu key.
- Media/visual QA: og:image, lazy/srcset, dedupe, private media filtering, rights contract và
  scene media-ID sanitizer đều có regression test.
- `.env` permission: `600`.

## Remaining Risks

- Free endpoint có latency cao và có thể rate-limit; chưa có fallback model.
- Website JavaScript-only có thể cần manual text hoặc connector chính thức.
- Production cần egress firewall/proxy để bổ sung chống DNS rebinding.
- Cần người vận hành duyệt nội dung nhạy cảm trước publish.
- Package `pkg_996c171218f2` cần Vbee credential/audio Ngọc Huyền và human review bản tin mới nhất
  trước khi có thể tạo master hoặc publish.
- Contract chỉ điều phối bước Codex production; API này không trực tiếp cung cấp TTS hay
  render video, nên production voice vẫn phụ thuộc tài nguyên trong workspace chạy prompt.
- Ảnh công khai vẫn có thể bị giới hạn bản quyền; người dùng phải xác nhận license/permission trước
  khi bật direct source-media reuse.

## Recommended Next Action

Nhập một nguồn thật vào Studio với `news_media_showcase` + `source_first`, kiểm tra danh sách ảnh
nguồn/quyền sử dụng rồi chạy prompt bằng Codex và duyệt hook preview human-first.

---
*Last updated: 2026-08-04 after audio delivery and motion continuity contract v2.3*
