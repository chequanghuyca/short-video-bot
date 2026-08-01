# Short Video Bot

## What This Is

Short Video Bot là một REST API dành cho một người vận hành nội dung. API nhận tối đa ba đường link công khai hoặc một đoạn văn bản, trích xuất dữ kiện có nguồn, dùng NVIDIA Nemotron 3 Ultra qua OpenRouter để tạo video brief, rồi trả về một prompt tiếng Việt có cấu trúc để Codex dựng video ngắn cho TikTok, Facebook Reels và YouTube Shorts.

MVP chỉ tạo evidence package, video brief và prompt; không tự đăng bài và không tự dựng video trong backend.

## Core Value

Biến các nguồn công khai thành một prompt dựng video có căn cứ, nguyên bản và đủ ổn định để Codex thực thi mà không bịa thêm dữ kiện.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [x] Có FastAPI REST API và Swagger UI dùng được trực tiếp.
- [x] Nhận URL công khai hoặc văn bản thủ công, có validation và giới hạn kích thước.
- [x] Chặn URL nội bộ và các trường hợp SSRF phổ biến.
- [x] Trích nội dung chính và metadata từ HTML.
- [x] Gọi OpenRouter bằng model cấu hình qua môi trường, không lộ API key.
- [x] Tách bước evidence extraction khỏi bước creative brief.
- [x] Validate mọi output của LLM trước khi trả về.
- [x] Trả source package, claims, warnings, video brief và prompt hoàn chỉnh cho Codex.
- [x] Có health/readiness, lỗi rõ ràng, test tự động và tài liệu chạy local.
- [x] Có trang hướng dẫn vận hành responsive tại `/huong-dan.html`.
- [x] Có Short Video Studio tại `/` để nhập nguồn/key/preset và nhận prompt mà không cần Swagger.
- [x] Hỗ trợ OpenRouter key theo từng request mà không lưu hoặc thay đổi cấu hình dùng chung.
- [x] Có preset `news_media_showcase` với contract card báo chí và renderer HTML tự chứa.
- [x] Pipeline trích và kiểm tra an toàn ảnh hero/article để Codex có media thật làm đầu vào.
- [x] Visual policy source-first/photorealistic/graphics cùng quyền sử dụng media rõ ràng.
- [x] Trang hướng dẫn giải thích đầy đủ request field, giá trị mặc định và trường hợp có thể xóa.
- [x] Prompt production v2 ép shot-level cinematic storytelling, motion continuity, voice/audio
  quality gate và hook preview trước full render.

### Out of Scope

- Tự động dựng MP4 trong backend — Codex/FFmpeg đảm nhiệm ở bước sau.
- Tự động đăng lên nền tảng social — cần approval, auth và policy riêng.
- Vượt paywall, CAPTCHA hoặc đăng nhập website — không an toàn và khó maintain.
- Crawler diện rộng hoặc search engine — MVP chỉ xử lý nguồn người dùng cung cấp.
- Queue phân tán, Redis và Celery — chưa cần ở lưu lượng MVP.
- Database lịch sử đầy đủ — sẽ thêm sau khi contract đầu ra được kiểm chứng.

## Context

- Người dùng ưu tiên thao tác qua Short Video Studio; Swagger được giữ cho debug/API integration.
- Model mục tiêu: `nvidia/nemotron-3-ultra-550b-a55b:free` trên OpenRouter.
- Free endpoint là text-only, có rate limit và không phù hợp dữ liệu mật/cá nhân.
- Prompt cuối phải tối ưu video dọc tiếng Việt nhưng không được biến bot thành content farm đọc lại bài báo.
- Bot cần hỗ trợ nội dung Facebook không tải được bằng trường `manual_text`.

## Constraints

- **Tech stack**: Python 3.10+, FastAPI, Pydantic và httpx — nhỏ gọn, Swagger tự sinh.
- **LLM**: OpenRouter API tương thích Chat Completions — model ID thay đổi được bằng biến môi trường.
- **Security**: API key chỉ tồn tại ở server config hoặc trong memory của request hiện tại, không
  persist/log; URL fetch phải kiểm tra scheme, port, DNS, redirect và response size.
- **Reliability**: Có timeout, retry giới hạn, backoff và thông báo partial failure.
- **Maintainability**: Không dùng LangChain, Redis, Celery hoặc framework orchestration trong MVP.
- **Git**: Không commit hoặc push theo yêu cầu người dùng.

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Python + FastAPI thay vì Go | Ecosystem extraction tốt, Swagger/Pydantic tích hợp trực tiếp, bottleneck nằm ở network/LLM | ✓ Implemented |
| Hai LLM pass | Tách dữ kiện khỏi sáng tạo, giảm nguy cơ hallucination | ✓ E2E verified |
| Function calling + app validation | Model hiện quảng bá tools/tool_choice nhưng không quảng bá strict structured output | ✓ E2E verified |
| Prompt builder deterministic | Giữ các guardrail và deliverable của Codex ổn định qua nhiều model response | ✓ Tested |
| Synchronous MVP | Dễ chạy qua Swagger, chỉ tối đa ba nguồn | ✓ Implemented |
| Hướng dẫn HTML tự chứa | Không thêm frontend framework/dependency; mở trực tiếp cùng FastAPI | ✓ Implemented |
| Bảng màu hành Thổ | Dùng nâu đất, vàng cát, cam đất và kem; không dùng xanh lá làm màu chủ đạo | ✓ Implemented |
| Scene là story beat, không phải slide | Codex phải tự tạo shot list, visual motif và transition logic trước khi render | ✓ Implemented |
| Voice placeholder không phải master | Chặn `say`/eSpeak ở final và yêu cầu voice/audio QA rõ ràng | ✓ Implemented |
| Request-scoped OpenRouter key | Cho UI chạy ngay nhưng không lưu key hoặc mutate shared client state | ✓ Implemented |
| Preset thay vì đổi mặc định | Giữ cinematic backward-compatible và thêm news-card theo nhu cầu | ✓ Implemented |
| HTML Studio tự chứa | Tránh frontend dependency, chạy cùng origin FastAPI và dễ maintain | ✓ Implemented |
| Media discovery là module riêng | Tách parsing ảnh khỏi text extractor và giữ fetcher chịu trách nhiệm SSRF | ✓ Implemented |
| Source-first có rights gate | Ưu tiên ảnh thật nhưng không coi URL công khai là license tái sử dụng | ✓ Implemented |
| Photorealistic human-first | Tránh infographic chung chung; vẫn chặn giả mạo người thật/sự kiện thật | ✓ Implemented |

---
*Last updated: 2026-08-01 after source-media and human-first visual refactor*
