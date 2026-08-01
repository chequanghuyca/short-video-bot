# Production Run — `pkg_af2ffc7558c5`

**Completed:** 2026-08-01  
**Output:** `outputs/pkg_af2ffc7558c5/`

## Goal

Thực thi `codex_prompt` đầu tiên thành một video short dọc 75 giây và bộ artifact có thể audit, không dùng media nguồn chưa rõ bản quyền và không tự động publish.

## Files and Screens

- `master.mp4`: video 1080x1920, 30 fps, H.264/AAC.
- `script.md`: kịch bản đã loại bỏ diễn đạt không có evidence.
- `storyboard.json`: 10 scene, timing, visual và claim mapping.
- `subtitles.srt`: 10 cue tiếng Việt, tối đa hai dòng.
- `sources.md`: nguồn, hash, claim mapping và quyền sử dụng.
- `platform-copy.json`: title/caption/hashtags/CTA/AI label cho ba nền tảng.
- `qa-report.md`: QA kỹ thuật, nội dung, bản quyền và bước duyệt thủ công.
- `_render/slides.html`: nguồn HTML/CSS của motion graphic.
- `_render/render.py`: pipeline TTS + FFmpeg có thể chạy lại.

## Behavior and Decisions

- Dùng đồ họa nguyên bản thay vì tải ảnh hoặc footage từ bài báo.
- Dùng giọng hệ thống macOS `Linh` tiếng Việt, không clone giọng.
- Loại “bật ngửa”, không thêm chi tiết cú sút chưa có evidence.
- Gắn nhãn phân tích cho nhận định về tầm quan trọng của trận Indonesia.
- Burn subtitle vào hình và đồng thời xuất file SRT riêng.
- Không publish hoặc thay đổi trạng thái trên nền tảng social.

## Verification

```bash
ffprobe -v error -count_frames -show_streams -show_format outputs/pkg_af2ffc7558c5/master.mp4
ffmpeg -i outputs/pkg_af2ffc7558c5/master.mp4 -vf 'blackdetect=d=0.30:pix_th=0.10' -an -f null -
ffmpeg -i outputs/pkg_af2ffc7558c5/master.mp4 -map 0:a:0 -af 'loudnorm=I=-16:LRA=11:TP=-1.5:print_format=json' -f null -
```

Kết quả:

- 1080x1920, 9:16, H.264, `yuv420p`.
- 30 fps, 2.250 frame, 75,000 giây.
- AAC LC stereo 48 kHz; -16,04 LUFS; -1,68 dBTP.
- Không phát hiện frame đen dài hơn 0,30 giây.
- Contact sheet đủ 10 cảnh, nội dung trong mobile safe area.
- JSON, claim IDs và SRT timing đều hợp lệ.

