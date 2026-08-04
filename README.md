# Short Video Bot

FastAPI service kèm giao diện HTML nhận URL công khai hoặc văn bản thủ công, trích dữ kiện có
nguồn, dùng NVIDIA Nemotron 3 Ultra qua OpenRouter để tạo video brief và trả về prompt hoàn chỉnh
cho Codex dựng video ngắn tiếng Việt.

MVP **không tự render video** và **không tự đăng social media**. Backend tạo một package có
thể audit; Codex/FFmpeg xử lý bước sản xuất sau đó.

## Tính năng

- Short Video Studio tại `/`: nhập OpenRouter key, nguồn, template và tạo/copy/download prompt
  mà không cần thao tác với Swagger.
- OpenRouter key có thể cấu hình trong `.env` hoặc gửi riêng cho từng request qua
  `X-OpenRouter-API-Key`; key theo request không được lưu hoặc ghi log.
- Hai preset production: `cinematic_editorial` và `news_media_showcase` dùng card báo chí chuyển
  động, có contract renderer HTML/CSS/JavaScript tự chứa.
- Trích `og:image`, ảnh hero/figure/lazy image, alt text, caption và dimensions; URL media được
  kiểm tra SSRF trước khi đưa vào source package.
- Ba chiến lược visual: `source_first`, `photorealistic` và `original_graphics`. Ảnh nguồn chỉ
  được đưa vào master khi người dùng xác nhận quyền sử dụng.
- Swagger UI tại `/docs`, ReDoc tại `/redoc` và OpenAPI tại `/openapi.json`.
- Nhận tối đa ba URL hoặc `manual_text` cho nguồn không thể crawl.
- Chặn các URL private, localhost, userinfo, port lạ và kiểm tra lại redirect.
- Giới hạn timeout, response size, content type và số redirect.
- Trích metadata và nội dung chính bằng Trafilatura, có fallback HTML parser.
- Hai lượt LLM: evidence extraction rồi creative video brief.
- Forced function calling, Pydantic validation và một repair retry.
- Prompt Codex v2 theo phong cách Cinematic Editorial Explainer, có shot-density, motion
  continuity, voice/audio contract, hook preview và visual QA.
- Prompt được dựng deterministic với guardrail về claim, asset, AI disclosure và publish.
- App API key tùy chọn, health/readiness và error response có request ID.

## Yêu cầu

- Python 3.10+
- Một OpenRouter API key
- Không cần FFmpeg để chạy bot; FFmpeg chỉ cần ở môi trường Codex render video.

## Chạy local

```bash
cd /Volumes/SSD/short-video-bot
/opt/homebrew/bin/python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
cp .env.example .env
```

OpenRouter key có thể đặt trong `.env` để dùng chung:

```dotenv
OPENROUTER_API_KEY=your-real-key
```

Hoặc để trống biến này và nhập key trực tiếp trong Short Video Studio cho mỗi lần chạy.

Không đưa `.env` vào Git. Sau đó chạy:

```bash
.venv/bin/python -m uvicorn app.main:app --reload
```

Mở:

- Short Video Studio: <http://127.0.0.1:8000/>
- Swagger: <http://127.0.0.1:8000/docs>
- Hướng dẫn: <http://127.0.0.1:8000/huong-dan.html>
- Health: <http://127.0.0.1:8000/health>
- Readiness: <http://127.0.0.1:8000/ready>

## Request mẫu

```bash
curl -X POST http://127.0.0.1:8000/v1/prompt-packages \
  -H 'Content-Type: application/json' \
  -H 'X-OpenRouter-API-Key: your-openrouter-key-if-env-is-empty' \
  -H 'X-API-Key: your-app-key-if-configured' \
  -d '{
    "urls": ["https://example.com/public-article"],
    "language": "vi-VN",
    "platforms": ["youtube_shorts", "facebook_reels", "tiktok"],
    "duration_seconds": 55,
    "template_preset": "news_media_showcase",
    "visual_asset_policy": "source_first",
    "source_media_rights_confirmed": false,
    "audience": "Người Việt Nam từ 18 đến 35 tuổi",
    "tone": "Nhanh, dễ hiểu, đáng tin cậy",
    "brand": {
      "channel_name": "Góc Nhìn Nhanh",
      "primary_color": "#FFD54A",
      "voice_style": "Giọng Việt Nam ấm, tự nhiên, kể chuyện hiện đại, không đọc đều như bản tin"
    }
  }'
```

Với Facebook hoặc trang không tải được, copy phần nội dung được phép sử dụng vào
`manual_text` thay vì tìm cách vượt đăng nhập/CAPTCHA:

```json
{
  "urls": [],
  "manual_text": "Nội dung tối thiểu 100 ký tự...",
  "duration_seconds": 55
}
```

Response gồm:

- `prompt_version`: phiên bản contract prompt; bản audio/continuity hiện tại là `2.3`.
- `template_preset`: preset production đã dùng để tạo brief và prompt.
- `sources`: metadata, hash, excerpt và `media_assets` đã qua URL safety validation.
- `claims`: claim status, source IDs và evidence.
- `contradictions`, `warnings`, `requires_human_review`.
- `video_brief`: ba hook, story-beat scene plan, CTA và platform notes.
- `codex_prompt`: prompt sẵn để đưa vào Codex.
- `usage`: token/cost do OpenRouter trả về.

## Cấu hình

| Biến | Mặc định | Ý nghĩa |
|------|----------|---------|
| `APP_API_KEY` | rỗng | Nếu có, endpoint generate yêu cầu `X-API-Key` |
| `OPENROUTER_API_KEY` | rỗng | Key dùng chung; có thể thay bằng key nhập trên Studio |
| `OPENROUTER_MODEL` | Nemotron free | Model ID có thể thay đổi không sửa code |
| `REQUEST_TIMEOUT_SECONDS` | 30 | Timeout tải từng nguồn |
| `LLM_TIMEOUT_SECONDS` | 180 | Timeout mỗi LLM call |
| `MAX_URLS` | 3 | Giới hạn vận hành; schema MVP hiện cũng giới hạn 3 |
| `MAX_SOURCE_BYTES` | 2 MB | Dung lượng download tối đa mỗi nguồn |
| `MAX_SOURCE_CHARS` | 30.000 | Nội dung tối đa mỗi nguồn đưa vào LLM |
| `MAX_TOTAL_SOURCE_CHARS` | 60.000 | Tổng nội dung tối đa mỗi request |
| `MAX_MEDIA_ASSETS_PER_SOURCE` | 12 | Số ảnh nguồn tối đa giữ lại trên mỗi bài |
| `MAX_REDIRECTS` | 3 | Số redirect tối đa |
| `MAX_CONCURRENT_GENERATIONS` | 2 | Giới hạn request generate đồng thời |

## Kiểm tra

```bash
ruff format --check .
ruff check .
pytest -q
```

UI không dùng framework hoặc dependency frontend. Trang HTML gọi cùng origin `/v1/config` và
`/v1/prompt-packages`; khi deploy ra ngoài máy cá nhân phải dùng HTTPS và nên bật `APP_API_KEY`.

Không cần key thật để chạy test; OpenRouter và HTTP source được mock.

## Giới hạn và vận hành production

- Free endpoint có thể rate-limit hoặc hết capacity; code có retry giới hạn nhưng chưa có
  fallback model.
- Không gửi dữ liệu mật, thông tin cá nhân, khuôn mặt hoặc giọng nói vào free endpoint.
- URL ảnh trong bài không đồng nghĩa có quyền tái sử dụng. Chỉ bật xác nhận quyền media khi bạn
  thực sự có license/permission; nếu không, pipeline chỉ dùng metadata ảnh làm reference.
- DNS/IP preflight chặn các trường hợp SSRF phổ biến. Production vẫn nên đặt service trong
  network có egress firewall/proxy để chống DNS rebinding ở tầng hạ tầng.
- Trang render hoàn toàn bằng JavaScript có thể trích xuất kém; không có headless browser trong
  MVP.
- LLM không phải nguồn xác minh độc lập. `requires_human_review=true` phải chặn publish ở quy
  trình vận hành bên ngoài.
- Để sản xuất chất lượng cao, nên chạy `codex_prompt` bằng GPT-5.6 Sol với reasoning High. Prompt
  yêu cầu voice tự nhiên; giọng hệ thống như macOS `say` chỉ phù hợp animatic, không phù hợp master.

Xem phạm vi và quyết định kỹ thuật trong [`.planning/`](.planning/PROJECT.md).
