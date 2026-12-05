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
- `interview.html`: Trang luyện phỏng vấn, chọn nguồn kiến thức và làm bài trắc nghiệm 30 câu có chấm điểm.
- `about.html`: Trang thông tin cá nhân.
- `sitemap.xml` & `robots.txt`: File hỗ trợ SEO.

## Nguồn dữ liệu câu hỏi phỏng vấn

Cập nhật ngày **05/12/2026**: đã nhập 10 PDF trong `interview/sources/` gồm `AWS.pdf`, `CV.pdf`, `DS.pdf`, `LLM.pdf`, `Linalg_pdf.pdf`, `NLP.pdf`, `RL.pdf`, `docker.pdf`, `oop.pdf` và `statistical_probability.pdf`.

Ngân hàng hiện có **1.682 câu hỏi/bài tập**, trong đó **1.422 mục có đáp án hoặc gợi ý** từ tài liệu. Xem [danh sách nguồn đã nhập](./interview/README.md#danh-sách-nguồn-đã-nhập) để đối chiếu tên file, chủ đề, số trang và số câu của từng nguồn.

Khi có thêm PDF, làm theo [hướng dẫn thêm hoặc thay file câu hỏi](./interview/README.md#khi-thêm-hoặc-thay-file-câu-hỏi). Bộ nhập dùng danh sách nguồn khai báo trong `interview/sources/catalog.json`; thêm file vào thư mục chưa tự động cập nhật cơ sở dữ liệu.

Mở [Interview](./interview.html) qua máy chủ HTTP hoặc GitHub Pages để làm bài. Trang tải JSON từ `interview/data/questions/`, cho chọn một/nhiều chủ đề hoặc tất cả, lấy 30 câu không trùng và chấm điểm theo thang 10 sau khi trả lời đủ 30 câu. Với câu tự luận, đáp án gốc là lựa chọn đúng và phương án nhiễu được lấy từ các câu khác cùng chủ đề. Tiến độ được lưu trên trình duyệt; sau khi nộp có thể xem lại câu sai và trang PDF chứa đáp án. Điểm đối chiếu theo tài liệu nguồn chưa được kiểm chứng toàn bộ. Chủ đề có ít hơn 30 câu phù hợp cần kết hợp với nguồn khác.

## Hướng dẫn cho AI (Tạo bài viết mới tự động)

Nếu bạn muốn nhờ một trợ lý AI (như ChatGPT, Gemini, Claude) viết bài mới và tự động chèn vào code của dự án một cách chuẩn xác nhất mà không làm hỏng cấu trúc các tính năng hiện tại, vui lòng gửi cho AI file hướng dẫn này: 
👉 [**AI_WRITER_GUIDE.md**](./AI_WRITER_GUIDE.md)

---

## Liên hệ

- GitHub: [@nghungvkck](https://github.com/nghungvkck)
- Email: [nghungvkck@gmail.com](mailto:nghungvkck@gmail.com)
- Blog: [nghung-blog](https://nghungvkck.github.io/)
