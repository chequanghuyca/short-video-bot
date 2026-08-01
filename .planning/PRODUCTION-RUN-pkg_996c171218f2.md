# Production Run — `pkg_996c171218f2`

**Run date:** 2026-08-01  
**Output:** `outputs/pkg_996c171218f2/`  
**Status:** Full visual video complete; master blocked by missing authenticated Vbee Ngọc Huyền voice.

## Goal

Sản xuất video short 55 giây từ prompt Dolphin theo Cinematic Editorial Explainer, có thể audit về dữ kiện, quyền asset, AI disclosure, chuyển động, caption và kỹ thuật; không tự động publish.

## Files and screens

- `hook-preview.mp4`: hook 7,1 giây đã qua visual gate.
- `video-only.mp4`: full visual timeline 55 giây, nhạc/SFX, chưa có voice.
- `creative-treatment.md`: câu hỏi trung tâm, narrative arc, motif, palette, voice/music plan.
- `script.md`: voice-over đã audit, pronunciation notes và chỉ dẫn diễn xuất.
- `storyboard.json`: 22 shot với motion, transition, claim mapping và rights.
- `asset-manifest.json`: nguồn gốc/quyền dùng hình, font, audio và trạng thái voice.
- `subtitles.srt`: 15 cue, tối đa hai dòng.
- `sources.md`: nguồn và claim mapping.
- `platform-copy.json`: copy cho YouTube Shorts, Facebook Reels và TikTok, có AI label.
- `qa-report.md`: factual, visual-motion, voice/audio, rights và technical QA.
- `_render/contact-sheet.png`: đại diện toàn video.
- `_render/render.py`: renderer Pillow/FFmpeg tái lập.

## Screen and behavior changes

- Không thay đổi screen/API/application code của repo.
- Thêm riêng production package trong `outputs/pkg_996c171218f2/`.
- Hook hiển thị ngay JMA 180 km/h và JTWC 230→240 km/h; không dùng từ “cãi nhau”.
- Narrative chuyển trọng tâm sang cơ chế bão xa → hoàn lưu → gió mùa tây nam → biển động.
- Mọi cảnh dùng key visual AI có nhãn `MINH HỌA AI`.
- Bản đồ là sơ đồ giải thích, không phải bản đồ dẫn đường.
- Không dùng media bài báo, logo cơ quan hoặc dependency mới.
- Không tạo `master.mp4` vì chưa có neural voice Ngọc Huyền hợp lệ; không đổi tên preview/video-only để che blocker.
- Không commit, không push, không publish.

## Verification

```bash
/Users/huy/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 \
  outputs/pkg_996c171218f2/_render/render.py --hook
/Users/huy/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 \
  outputs/pkg_996c171218f2/_render/render.py
ffprobe -v error -count_frames -show_streams -show_format \
  outputs/pkg_996c171218f2/video-only.mp4
ffmpeg -i outputs/pkg_996c171218f2/video-only.mp4 \
  -vf 'blackdetect=d=0.30:pix_th=0.10' -an -f null -
ffmpeg -i outputs/pkg_996c171218f2/video-only.mp4 \
  -vf 'freezedetect=n=-50dB:d=1.5' -an -f null -
```

Kết quả:

- 55,000 giây; 1.650 frame; 1080×1920; 30 fps; H.264 `yuv420p`.
- AAC stereo 48 kHz; music-only -17,72 LUFS, -5,68 dBTP.
- Không có đoạn đen; không có đoạn gần tĩnh ≥1,5 giây theo detector.
- 22 shot liên tục từ 0 đến 55 giây; 15 cue SRT; JSON hợp lệ.
- Contact sheet đã duyệt thủ công; không có slide lặp chỉ thay chữ.

## Required follow-up

Cần đăng nhập Vbee hoặc cung cấp API credential có quyền dùng HN–Ngọc Huyền, sau đó tạo voice theo beat, duck music, normalize master và thực hiện human review thời tiết trước khi publish.
