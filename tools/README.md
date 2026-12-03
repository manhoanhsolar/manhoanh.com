# Công cụ tạo trang manhoanh.com

- `build_pages.py`: đọc các tệp danh mục (`*-products.json`, `*-specs.json`) và bài tư vấn (`bai-viet/*.md`), tạo thư mục `_site` gồm trang sản phẩm, danh mục, trang Tuyên Quang, giới thiệu, sitemap, robots.txt, llms.txt và tệp OpenAI Product Feed (`feeds/`).
- `check_site.py`: kiểm thử `_site` (JSON-LD, canonical, sitemap, robots). Lỗi thì bản dựng dừng, không đăng web.

Chạy thử trên máy: `python3 tools/build_pages.py && python3 tools/check_site.py`

Đăng web: GitHub Actions (`.github/workflows/pages.yml`) tự chạy khi có thay đổi trên nhánh `main`. Bản dự phòng: Cloudflare Pages `manhoanh-com.pages.dev`, cùng lệnh dựng, thư mục kết quả `_site`.

Nguyên tắc: không tự tạo giá, tồn kho, thương hiệu hay thông tin doanh nghiệp; chỉ dùng dữ liệu có nguồn.

Lưu ý: ứng dụng "Cloudflare Workers and Pages" trên GitHub phải được cấp quyền vào kho manhoanh.com (Settings → Applications → Configure), nếu không bản dự phòng sẽ không tự cập nhật.
