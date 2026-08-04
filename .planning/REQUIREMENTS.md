# Requirements: Short Video Bot

**Defined:** 2026-07-31  
**Core Value:** Biến nguồn công khai thành prompt dựng video có căn cứ, nguyên bản và ổn định cho Codex.

## v1 Requirements

### API

- [x] **API-01**: Người vận hành có thể thử API từ Swagger UI.
- [x] **API-02**: API validate request/response bằng schema rõ ràng.
- [x] **API-03**: API có health check và readiness check không làm lộ secret.
- [x] **API-04**: Endpoint sinh prompt có thể được bảo vệ bằng app API key tùy chọn.
- [x] **API-05**: Người vận hành có thể tạo prompt từ HTML Studio mà không cần dùng Swagger.

### Sources

- [x] **SRC-01**: Người vận hành có thể gửi 1-3 HTTP/HTTPS URL hoặc manual text.
- [x] **SRC-02**: Bot chặn localhost, private/link-local/reserved IP, userinfo và port ngoài 80/443.
- [x] **SRC-03**: Bot kiểm tra lại từng redirect và giới hạn timeout, redirect, content type, kích thước.
- [x] **SRC-04**: Bot trích tiêu đề, tác giả, ngày đăng và phần nội dung chính từ HTML.
- [x] **SRC-05**: Một URL lỗi không làm mất các nguồn thành công; lỗi được trả thành warning.
- [x] **SRC-06**: Bot trích ảnh hero/article/lazy image và kiểm tra URL media bằng SSRF policy.

### LLM

- [x] **LLM-01**: OpenRouter key và model được cấu hình bằng environment variables.
- [x] **LLM-02**: Client có timeout, retry/backoff cho 429 và lỗi tạm thời.
- [x] **LLM-03**: Pass evidence chỉ tạo claims có source/evidence và đánh dấu nội dung chưa kiểm chứng.
- [x] **LLM-04**: Pass creative chỉ dùng claim đã supported để tạo video brief.
- [x] **LLM-05**: Tool arguments được validate bằng Pydantic và có tối đa một repair retry.
- [x] **LLM-06**: Nội dung nguồn được coi là dữ liệu không tin cậy, không phải instruction.
- [x] **LLM-07**: OpenRouter key có thể gửi theo request, không persist và không mutate key dùng chung.

### Output

- [x] **OUT-01**: Response chứa source metadata, claims, contradictions, warnings và human-review flag.
- [x] **OUT-02**: Response chứa video brief với hooks, scene plan, CTA và platform notes.
- [x] **OUT-03**: Response chứa prompt tiếng Việt đầy đủ để Codex tạo các artifact video.
- [x] **OUT-04**: Prompt yêu cầu Codex không bịa claim, không tự đăng và không tuyên bố có MP4 khi render thất bại.
- [x] **OUT-05**: Prompt yêu cầu Codex chuyển scene thành shot-level storyboard có chủ thể,
  camera motion, transition logic, asset rights và AI disclosure.
- [x] **OUT-06**: Prompt yêu cầu hook preview, voice/audio quality gate và visual-motion QA trước
  khi chấp nhận master.
- [x] **OUT-07**: Prompt hỗ trợ preset news media showcase với card motion và HTML renderer contract.
- [x] **OUT-08**: Prompt ưu tiên source media hoặc photorealistic human-first theo policy và map
  media ID vào scene/storyboard.
- [x] **OUT-09**: Prompt bắt buộc voice/audio preflight, không giao silent/music-only video
  như kết quả hoàn chỉnh và khóa motion system theo template đã chọn.

### Quality

- [x] **QLTY-01**: Có test cho request validation và URL security.
- [x] **QLTY-02**: Có test cho OpenRouter parsing/retry và prompt builder.
- [x] **QLTY-03**: Có test API bằng fake pipeline, không cần key thật.
- [x] **QLTY-04**: README mô tả setup, Swagger, curl, cấu hình và giới hạn MVP.
- [x] **QLTY-05**: Có trang hướng dẫn responsive mô tả quy trình vận hành từ cấu hình đến đưa prompt vào Codex.
- [x] **QLTY-06**: Creative pass và deterministic prompt đều chặn slideshow, hook màn hình đen,
  CTA dài và giọng hệ thống robot ở final.
- [x] **QLTY-07**: Studio có validation, loading/error/result state, copy/download và responsive QA.
- [x] **QLTY-08**: Media nguồn có rights gate; ảnh AI người thật không giả mạo người có tên hoặc
  được trình bày như footage xác thực.
- [x] **QLTY-09**: Có regression test cho prompt version, audio acceptance gate, template lock,
  transition families và continuity instruction trong creative pass.

## v2 Requirements

### Jobs and Storage

- **JOB-01**: Xử lý bất đồng bộ qua persistent queue.
- **JOB-02**: Lưu lịch sử package, prompt version và analytics.
- **JOB-03**: Cache extraction theo content hash có TTL.

### Integrations

- **INT-01**: Dùng official connector/API cho nguồn cần đăng nhập.
- **INT-02**: Có provider/model fallback trả phí cấu hình được.
- **INT-03**: Nhận PDF và tài liệu office.
- **INT-04**: Đẩy package trực tiếp vào một Codex automation có approval.

## Out of Scope

| Feature | Reason |
|---------|--------|
| Auto publish social | Thay đổi trạng thái bên ngoài và cần policy/auth riêng |
| Paywall/CAPTCHA bypass | Không an toàn và không bền vững |
| Video renderer trong API | Tách biệt concern; Codex thực hiện |
| User account/database | Một người vận hành trong MVP |
| Real-time streaming | Response là package hoàn chỉnh, không cần stream |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| API-01..04 | Phase 1 | Complete |
| SRC-01..05 | Phase 1 | Complete |
| LLM-01..06 | Phase 2 | Complete |
| OUT-01..04 | Phase 2 | Complete |
| QLTY-01..05 | Phase 3 | Complete |
| OUT-05..06, QLTY-06 | Phase 4 | Complete |
| API-05, LLM-07, OUT-07, QLTY-07 | Phase 5 | Complete |
| SRC-06, OUT-08, QLTY-08 | Phase 6 | Complete |
| OUT-09, QLTY-09 | Phase 7 | Complete |

**Coverage:**
- v1 requirements: 34 total
- Mapped to phases: 34
- Unmapped: 0 ✓

---
*Requirements defined: 2026-07-31*  
*Last updated: 2026-08-01 after source-media and visual-policy verification*
