from app.services.media import extract_source_media


def test_extracts_hero_lazy_images_and_best_srcset_candidate() -> None:
    html = """
    <html><head>
      <meta property="og:image" content="/media/hero.jpg">
      <meta property="og:image:alt" content="  Người thật tại hiện trường  ">
    </head><body><article>
      <figure>
        <img src="/media/placeholder.svg"
             srcset="/media/scene-480.jpg 480w, /media/scene-1600.jpg 1600w"
             width="1600" height="900">
        <figcaption>Nhân viên cứu hộ đang làm việc.</figcaption>
      </figure>
    </article></body></html>
    """

    media = extract_source_media(
        source_id="source_1",
        base_url="https://example.com/news/story",
        html=html,
        max_assets=12,
    )

    assert len(media) == 2
    assert media[0].id == "source_1_media_1"
    assert str(media[0].url) == "https://example.com/media/hero.jpg"
    assert media[0].alt_text == "Người thật tại hiện trường"
    assert str(media[1].url) == "https://example.com/media/scene-1600.jpg"
    assert media[1].alt_text == "Nhân viên cứu hộ đang làm việc."


def test_deduplicates_and_skips_tracking_or_tiny_images() -> None:
    html = """
    <html><body>
      <img src="https://cdn.example.com/photo.jpg" width="1200" height="800" alt="Ảnh chính">
      <img src="https://cdn.example.com/photo.jpg#duplicate" alt="Trùng">
      <img src="https://cdn.example.com/tracking-pixel.png" width="1" height="1">
      <img src="https://cdn.example.com/logo.svg" width="900" height="300">
    </body></html>
    """

    media = extract_source_media(
        source_id="source_2",
        base_url="https://example.com/article",
        html=html,
        max_assets=12,
    )

    assert len(media) == 1
    assert media[0].id == "source_2_media_1"
    assert media[0].alt_text == "Ảnh chính"
