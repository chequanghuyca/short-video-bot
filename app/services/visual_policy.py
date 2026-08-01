from app.models import PromptPackageRequest, VisualAssetPolicy


def creative_visual_instruction(request: PromptPackageRequest) -> str:
    if request.visual_asset_policy == VisualAssetPolicy.ORIGINAL_GRAPHICS:
        return (
            "Dùng motion graphics/editorial illustration nguyên bản; chỉ dùng sơ đồ khi nó giúp "
            "giải thích claim. Không tạo infographic trang trí không mang thông tin."
        )

    rights_instruction = (
        "Người dùng đã xác nhận quyền dùng media nguồn: ưu tiên preferred_media_ids phù hợp và "
        "giữ đúng ngữ cảnh/caption."
        if request.source_media_rights_confirmed
        else "Media nguồn chỉ là reference: không yêu cầu dùng trực tiếp; mô tả một cảnh mới, độc "
        "lập và chân thật dựa trên claim/alt text, không sao chép bố cục ảnh nguồn."
    )
    if request.visual_asset_policy == VisualAssetPolicy.PHOTOREALISTIC:
        return (
            "Ưu tiên documentary photorealism và hành động của con người. Mỗi scene nên mô tả chủ "
            "thể, hành động, bối cảnh, ánh sáng và camera như footage thật. Không dùng bản đồ xé "
            "giấy, node network, icon chat hoặc infographic trừ khi claim thực sự cần giải thích "
            "dữ liệu. " + rights_instruction
        )
    return (
        "Thực hiện source-first: kiểm tra media nguồn trước khi đề xuất visual. Ảnh thật phù hợp "
        "được ưu tiên hơn ảnh AI; khi thiếu coverage, dùng documentary photorealism với người đang "
        "hành động thay vì đồ họa trừu tượng. " + rights_instruction
    )


def production_visual_contract(request: PromptPackageRequest) -> str:
    if request.visual_asset_policy == VisualAssetPolicy.ORIGINAL_GRAPHICS:
        return """ORIGINAL GRAPHICS

- Dùng illustration/motion graphics nguyên bản khi chúng truyền đạt claim tốt hơn ảnh thật.
- Không tạo infographic trang trí, node network, bản đồ xé giấy hoặc icon hội thoại chỉ để lấp chỗ.
- Sơ đồ và data visualization phải có dữ liệu/quan hệ được supported claim trực tiếp hỗ trợ."""

    if request.source_media_rights_confirmed:
        source_media_rules = """- Người dùng đã xác nhận có quyền dùng media nguồn cho production.
- Ưu tiên `source_image` có `source_media_id` phù hợp trước khi tạo asset mới. Tải media chỉ từ URL
  đã có trong SOURCE_PACKAGE; không đoán URL, không scrape thêm trang và không vượt auth/paywall.
- Giữ caption/ngữ cảnh, không xóa watermark, không làm sai ý ảnh. Ghi URL, credit, rights basis
  `user_confirmed` và hash file vào `asset-manifest.json`."""
    else:
        source_media_rules = """- Người dùng CHƯA xác nhận quyền dùng media nguồn.
- Không đưa trực tiếp file ảnh nguồn vào master. Media URL/alt/caption chỉ là reference biên tập.
- Có thể tạo một cảnh photorealistic độc lập dựa trên supported claim và mô tả tổng quát, nhưng
  không sao chép bố cục, watermark, phong cách độc đáo hoặc khuôn mặt trong ảnh nguồn."""

    policy_heading = (
        "PHOTOREALISTIC HUMAN-FIRST"
        if request.visual_asset_policy == VisualAssetPolicy.PHOTOREALISTIC
        else "SOURCE-FIRST, PHOTOREALISTIC FALLBACK"
    )
    return f"""{policy_heading}

THỨ TỰ QUYẾT ĐỊNH ASSET

1. Kiểm kê `media_assets` trong SOURCE_PACKAGE và map chúng vào claim/story beat bằng
   `preferred_media_ids`.
2. Nếu được phép dùng và ảnh liên quan, dùng ảnh thật làm hero/B-roll; animate bằng crop, parallax,
   camera push hoặc layered depth nhưng không làm sai bối cảnh.
3. Nếu không có coverage, tạo documentary photorealism: người trưởng thành không định danh đang
   thực hiện hành động liên quan, bối cảnh đời thực, ánh sáng tự nhiên, camera/lens cụ thể, texture
   da và vật liệu chân thật. Ưu tiên medium/close shot, biểu cảm và chuyển động có mục đích.
4. Chỉ dùng map/diagram/data graphic khi claim cần vị trí, quy trình hoặc số liệu. Không dùng hình
   trừu tượng kiểu bản đồ xé giấy + node network + icon chat làm key visual chung chung.

CHẤT LƯỢNG ẢNH SINH

- Khi cần `generated_photoreal` và workspace có image-generation tool, bắt buộc dùng tool đó để
  tạo bitmap chân thật. HTML/CSS/Pillow chỉ dùng để layout, mask và motion; không dùng hình khối,
  gradient hay silhouette thay cho ảnh người rồi gọi đó là photorealistic.
- Prompt ảnh phải nêu rõ người đang làm gì, địa điểm, thời điểm, ánh sáng, framing, lens/camera,
  độ sâu trường ảnh và chi tiết môi trường. Tránh các từ chung chung như "cinematic scene".
- Tạo coverage có chủ đích: establishing, human medium shot, action close-up và detail insert.
  Không dùng một ảnh hero kéo dài cả video hoặc sinh nhiều ảnh gần như giống nhau.
- Nếu story tự nhiên có nhân vật, hook 0-2 giây ưu tiên khuôn mặt/động tác thật hoặc ảnh nguồn mạnh
  nhất; không mở bằng sơ đồ, logo, UI hay title card đứng yên.

{source_media_rules}

NGƯỜI THẬT VÀ TÍNH XÁC THỰC

- Với người có tên/nhân vật công chúng, chỉ dùng media được cấp quyền; không tạo khuôn mặt giả mạo
  họ và không gán hành động/phát ngôn không có trong evidence.
- Cảnh AI photorealistic chỉ dùng người hư cấu, không định danh. Không tạo chi tiết khiến người
  xem hiểu đây là footage thật của sự kiện có thật; hiển thị nhãn
  `HÌNH ẢNH MINH HỌA BẰNG AI` trong cảnh.
- Với tội phạm, chiến tranh, chính trị, y tế, trẻ em hoặc sự kiện gây tổn hại danh tiếng, không tạo
  cảnh photorealistic giật gân. Dùng media có quyền hoặc tái hiện trung tính, có nhãn rõ ràng.
- Không ép có người nếu chủ đề không tự nhiên liên quan con người. Khi đó ưu tiên địa điểm, vật thể,
  quy trình hoặc footage môi trường chân thật thay vì chèn stock reaction vô nghĩa."""
