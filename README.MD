# nghung-Blog

Chào mọi người, mình là Hưng. Đây là mã nguồn trang blog cá nhân của mình, nơi chia sẻ các kiến thức về Học máy (Machine Learning), Trí tuệ nhân tạo (AI), Cơ sở dữ liệu và các chủ đề liên quan.

## Tổng quan Hệ thống (System Overview)

Dự án này là một trang web tĩnh (Static Web) hoàn toàn không sử dụng Backend, được xây dựng bằng **HTML, CSS và Javascript thuần**. Mặc dù là web tĩnh, dự án đã được tích hợp nhiều tính năng hiện đại để tối ưu hóa trải nghiệm người dùng (UX) và chuẩn SEO.

### Các tính năng nổi bật:
- 🌙 **Chế độ Tối/Sáng (Dark Mode):** Cho phép người dùng chuyển đổi giao diện sáng/tối dễ dàng, tự động lưu trạng thái (Preference) vào trình duyệt.
- 🔍 **Tìm kiếm và Phân loại (Search & Filter):** Thanh tìm kiếm và bộ lọc theo thẻ (Tags) hoạt động tức thời trên giao diện (Real-time client-side filtering) mà không cần tải lại trang.
- 📖 **Trải nghiệm đọc tối ưu:** 
  - Thanh tiến trình đọc (Reading Progress Bar).
  - Tự động tạo Mục lục (Table of Contents - TOC) từ các thẻ Heading (`<h2>`, `<h3>`).
  - Nút cuộn lên đầu trang (Scroll to Top).
- 💬 **Hệ thống Bình luận:** Tích hợp **Utterances** (dựa trên GitHub Issues) để quản lý bình luận một cách tự nhiên và an toàn.
- 🌐 **Tối ưu chuẩn SEO:** Hỗ trợ đầy đủ các thẻ Open Graph (cho Facebook, LinkedIn chia sẻ), `sitemap.xml` và `robots.txt`.
- 💻 **Syntax Highlighting:** Sử dụng `Highlight.js` để tự động tô màu các đoạn code snippet trong bài viết.

## Cấu trúc thư mục

- `pages/`: Chứa tất cả các bài viết của Blog (Mỗi bài là một file `.html`).
- `css/`: Chứa các file định dạng giao diện (`style.css`, `article.css`).
- `js/`: Chứa mã Javascript xử lý logic (`article.js` cho TOC, `features.js` cho Dark mode, Search, Progress bar...).
- `images/`: Nơi lưu trữ hình ảnh của toàn bộ blog.
- `interview/`: [Ngân hàng câu hỏi và đáp án](./interview/README.md), gồm nguồn PDF (`sources/`), dữ liệu (`data/`), SQLite (`database/`), công cụ (`scripts/`), kiểm tra (`tests/`) và báo cáo (`reports/`).
- `index.html`: Trang chủ của blog.
- `interview.html`: Trang xem câu hỏi theo chủ đề; hiện có 55 câu Docker trong cùng một danh sách (35 lý thuyết và 20 thực hành lệnh).
- `about.html`: Trang thông tin cá nhân.
- `sitemap.xml` & `robots.txt`: File hỗ trợ SEO.

## Nguồn dữ liệu câu hỏi phỏng vấn

Cập nhật ngày **05/12/2026**: giữ nguyên toàn bộ `interview/sources/` với 10 PDF và catalog gốc. Dữ liệu câu hỏi, đáp án, override và cache trích xuất của 9 chủ đề ngoài Docker đã được xóa để làm lại.

Ngân hàng hiện có **55 câu Docker** gộp trong `interview/data/questions/docker.json`: 35 câu lý thuyết từ PDF 21 trang và 20 câu thực hành lệnh được biên soạn riêng. SQLite và báo cáo nhập chỉ thống kê 35 câu từ PDF. Xem [hướng dẫn ngân hàng câu hỏi](./interview/README.md) để biết cấu trúc hiện tại.

`interview/sources/` chỉ là kho tài liệu cá nhân; script không đọc PDF hay catalog trong đó. `build.py` chỉ đọc câu hỏi từ SQLite và xuất JSON cho các chủ đề trong `interview/data/active-topics.json`, hiện là `docker`. Xem [hướng dẫn bật chủ đề trong cơ sở dữ liệu](./interview/README.md#enable-another-database-topic).

Mở [Interview](./interview.html) qua máy chủ HTTP hoặc GitHub Pages, bấm Docker để xem câu hỏi. **35 câu lý thuyết giữ nguyên nội dung và ID; toàn bộ đáp án lý thuyết Docker đã được xóa khỏi JSON câu hỏi và SQLite.** Các bộ ngoài Docker hiện chỉ còn PDF nguồn để làm lại sau.

Trang đánh số liên tục **1–55**: 35 câu lý thuyết giữ nguyên, không hiển thị đáp án; tiếp theo là 20 câu thực hành lệnh Docker: nhập lệnh vào ô một dòng, bấm **Check** hoặc Enter để nhận kết quả đúng/sai. Bộ chấm chạy trong trình duyệt, không thực thi lệnh. Các câu thực hành được biên soạn riêng, không nằm trong thống kê PDF/SQLite và được giữ lại trong file câu hỏi chung khi xuất lại từ SQLite. File này cũng là nguồn biên soạn bài tập lệnh, cần giữ trong Git để tránh mất dữ liệu khi build lại. Trang không tạo đề 30 câu hoặc lưu tiến độ. PDF gốc và bảng `source_pages` trong SQLite giữ nội dung nguồn để đối chiếu. Đã xóa hai thư mục `interview/data/practice/` và `interview/data/extracted/`; build chỉ đọc các bản ghi câu hỏi trong SQLite, không tách lại nội dung trang nguồn. Đã bỏ chức năng nhập PDF, OCR và các tùy chọn `--extract`, `--ocr`, `--cache`. Đáp án lý thuyết Docker đã được xóa trong SQLite; `interview/data/overrides.json` tiếp tục ẩn đáp án khi xuất JSON bằng quy tắc chung cho Docker. Override chỉ áp dụng cho website; cả hai script đều mở SQLite ở chế độ chỉ đọc. Sửa lý thuyết lâu dài trong SQLite và giữ chỉ mục tìm kiếm, hash nội dung đồng bộ. JSON công khai đã bỏ các trường rỗng và metadata lặp; metadata nhập PDF đầy đủ vẫn nằm trong SQLite.

Giao diện nằm trong `interview.html`, `js/interview.js` và `css/interview.css`. Muốn kết nối lại chủ đề khác, cập nhật `ENABLED_TOPIC_IDS` trong `js/interview.js`; thêm tài liệu vào kho lưu trữ hoặc xuất dữ liệu không tự bật chủ đề đó trên trang.

## Hướng dẫn cho AI (Tạo bài viết mới tự động)

Nếu bạn muốn nhờ một trợ lý AI (như ChatGPT, Gemini, Claude) viết bài mới và tự động chèn vào code của dự án một cách chuẩn xác nhất mà không làm hỏng cấu trúc các tính năng hiện tại, vui lòng gửi cho AI file hướng dẫn này: 
👉 [**AI_WRITER_GUIDE.md**](./AI_WRITER_GUIDE.md)

---

## Liên hệ

- GitHub: [@nghungvkck](https://github.com/nghungvkck)
- Email: [nghungvkck@gmail.com](mailto:nghungvkck@gmail.com)
- Blog: [nghung-blog](https://nghungvkck.github.io/)
