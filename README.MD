# nghung-Blog

Xin chào, mình là Hưng. Đây là trang cá nhân và blog của mình, nơi ghi lại quá trình học tập, chia sẻ kiến thức về Trí tuệ nhân tạo, Học máy, Cơ sở dữ liệu và lập trình.

Blog cũng có góc ôn tập phỏng vấn để củng cố kiến thức và thực hành các câu lệnh thường dùng.

## Tính năng nổi bật

- **Tìm kiếm và lọc bài viết:** Tìm nhanh nội dung theo từ khóa và thẻ chủ đề.
- **Giao diện sáng/tối:** Chuyển đổi giao diện và ghi nhớ lựa chọn cho lần truy cập sau.
- **Hỗ trợ đọc bài:** Mục lục tự động, thanh tiến trình đọc và nút quay về đầu trang.
- **Hiển thị mã nguồn:** Tô màu cú pháp giúp các ví dụ lập trình dễ theo dõi.
- **Bình luận qua GitHub:** Trao đổi và đóng góp ý kiến ngay dưới bài viết.
- **Ôn tập phỏng vấn:** 1287 câu hỏi và bài thực hành thuộc 10 chủ đề, hỗ trợ tự viết câu trả lời, đọc hiểu mã và luyện lệnh Docker.

## Ôn tập phỏng vấn

Mở [interview.html](interview.html) qua HTTP server hoặc GitHub Pages, sau đó chọn chủ đề:

| Chủ đề | Nội dung | Tổng số câu |
| --- | --- | ---: |
| Docker | 35 câu lý thuyết, 20 bài thực hành lệnh, 40 bài đọc mã và 10 bài viết trọn Dockerfile/Compose/cấu hình | 105 |
| Computer Vision | 60 câu tự luận về kiến trúc mô hình và thuật toán, 30 bài đọc mã OpenCV/PyTorch | 90 |
| AWS | 100 câu trắc nghiệm, 20 bài đọc và phân tích code Python/Boto3 | 120 |
| LLM & NLP | 151 câu tự luận, 50 bài đọc/sửa/hoàn thiện code thư viện | 201 |
| Data Science | 181 câu tự luận về thống kê, phân tích dữ liệu, Machine Learning, Deep Learning và NLP | 181 |
| Databases | 50 câu tự luận, 20 bài viết truy vấn SQL với các bảng liên kết và dữ liệu mẫu | 70 |
| Embedded Linux | 200 bài lệnh có nút Check, chia 10 nhóm từ cơ bản đến nâng cao | 200 |
| Git | 50 nhiệm vụ nhập nhiều dòng lệnh, từ commit và merge đến remote, stash, rebase và khôi phục | 50 |
| MCU & FreeRTOS | 90 câu nền tảng C/MCU/giao tiếp/RTOS, 20 bài tìm và sửa bug, 10 bài viết C và giải thích luồng hệ thống | 120 |
| Đại số tuyến tính & Xác suất thống kê | 150 câu tính toán điền kết quả số: 15 cơ bản, 75 trung cấp, 60 nâng cao | 150 |
| **Tổng cộng** | | **1287** |

Các bài code LLM sử dụng LangChain, LangGraph, Transformers, Datasets, PEFT, Sentence Transformers, tiktoken và spaCy. Câu hỏi Computer Vision tập trung vào xử lý ảnh, CNN, kiến trúc backbone, attention, phát hiện vật thể, phân đoạn ảnh và thuật toán huấn luyện.

Mỗi màn hình hiển thị một câu hỏi, có bảng số câu và nút Trước/Sau để điều hướng. Câu tự luận và đọc mã có ô tự viết, không có đáp án mẫu hay chấm điểm. Nội dung tự viết được giữ khi chuyển câu trong cùng chủ đề; chọn lại chủ đề hoặc tải lại trang sẽ xóa nội dung. Trang không lưu câu trả lời vào bộ nhớ trình duyệt hay máy chủ.

Bài lệnh Docker có nút **Check** và phản hồi đúng/sai. Câu trắc nghiệm AWS hiển thị kết quả ngay khi chọn đáp án. Mã nguồn và lệnh chỉ được hiển thị hoặc so sánh trong trình duyệt, không được thực thi.

## Dữ liệu câu hỏi

- [interview/database/interview.sqlite3](interview/database/interview.sqlite3): dữ liệu gốc của 667 câu hỏi và metadata cho 10 chủ đề.
- [interview/data/questions/](interview/data/questions/): JSON phục vụ website, gồm câu hỏi xuất từ SQLite và 620 bài thực hành biên soạn thêm. Các bài thực hành này được lưu trực tiếp trong JSON, không nằm trong SQLite.
- [interview/sources/](interview/sources/): tài liệu nguồn lưu trữ; các script không đọc thư mục này.
- [interview/reports/](interview/reports/): thống kê, báo cáo rà soát và ghi nhận các chỉnh sửa câu hỏi.

Xem [hướng dẫn ngân hàng câu hỏi](interview/README.md) để biết cấu trúc dữ liệu, cách chỉnh sửa và quy tắc xuất JSON. Giữ các JSON chủ đề khi chạy lại exporter để bảo toàn bài thực hành.

## Chạy trên máy

Từ thư mục gốc dự án:

```bash
python3 -m http.server 8000
```

Mở `http://localhost:8000/` để xem blog hoặc `http://localhost:8000/interview.html` để ôn phỏng vấn.

## Xuất dữ liệu và kiểm tra

Các script Python chỉ dùng thư viện chuẩn. Exporter mở SQLite ở chế độ chỉ đọc và giữ lại các bài thực hành đang có trong JSON.

```bash
rtk proxy python3 interview/scripts/build.py
rtk proxy python3 interview/scripts/query.py --topics
rtk proxy python3 -m unittest discover -s interview/tests -p 'test_*.py'
rtk proxy node --test interview/tests/test_commands.mjs interview/tests/test_quiz.mjs interview/tests/test_numeric.mjs interview/tests/test_math_prompt.mjs
```

Các lệnh trên dùng `rtk` theo quy ước của dự án. Nếu máy chưa cài `rtk`, chạy trực tiếp phần lệnh bắt đầu từ `python3` hoặc `node`.

Chủ đề Databases có 50 câu lý thuyết và 20 bài tự viết truy vấn SQLite 3. Mỗi bài SQL hiển thị cấu trúc bốn bảng liên kết cùng dữ liệu mẫu; ô nhập nhiều dòng dùng để tự luyện, không thực thi hay chấm điểm truy vấn. Có thể tải dữ liệu tại [shop.sql](interview/data/sql/shop.sql).

Embedded Linux gồm 200 bài thực hành lệnh, mỗi nhóm 20 câu: Linux Fundamentals, File System & Directory Structure, Process & Thread Management, File Permissions & Ownership, Service & System Management, Shell & Bash Scripting, Network, Hardware & Embedded Linux, Package Management & Docker, Troubleshooting & Debugging. Tất cả có nút **Check** và phản hồi đúng/sai. Bộ so đáp án chấp nhận các dạng đã khai báo, bỏ qua khoảng trắng giữa từ; dấu nháy, nội dung trong dấu nháy và thứ tự cờ phải khớp một dạng đáp án. Lệnh chỉ được so sánh dưới dạng văn bản, không thực thi. Đề ghi rõ khi cần quyền root, systemd, BusyBox hoặc công cụ tùy chọn.

Các bài lệnh Embedded Linux được biên soạn trực tiếp trong [embedded-linux.json](interview/data/questions/embedded-linux.json). SQLite chỉ lưu metadata chủ đề và nguồn lưu trữ cho bộ này; toàn bộ 200 bài cùng đáp án được exporter giữ lại từ JSON.

Git gồm 50 nhiệm vụ trong [git.json](interview/data/questions/git.json), chia 5 nhóm, mỗi nhóm 10 bài. Mỗi đề nêu trạng thái ban đầu, mục tiêu và thứ tự thao tác. Nhập một lệnh Git mỗi dòng, Enter để xuống dòng và bấm **Check** để kiểm tra toàn bộ chuỗi. Bộ so chấp nhận các biến thể khai báo theo từng bước, bỏ qua dòng trống, khoảng trắng giữa từ và cách đặt dấu nháy cho cùng giá trị literal; giữ nguyên nội dung tham số và thứ tự bước/cờ. Đây là so văn bản, không mô phỏng trạng thái repository và không thực thi lệnh. Nội dung nhập chỉ giữ tạm khi chuyển câu. SQLite chỉ lưu metadata cho chủ đề Git; exporter giữ nguyên các bài trong JSON.

MCU & FreeRTOS dành cho người dưới 2 năm kinh nghiệm, gồm 6 nhóm: C & Memory (35), MCU Hardware & Interrupts (20), UART/SPI/I2C (20), FreeRTOS (15), Debugging (20), Coding & System Flow (10). Câu hỏi dùng tiếng Anh như các bộ hiện có. 90 câu tự luận lưu trong SQLite; 30 bài code biên soạn trực tiếp trong [freertos.json](interview/data/questions/freertos.json). Đề nêu rõ giả định và các lỗi cố ý; bài viết C có ô nhập lớn. Các câu đều tự luyện, không có đáp án mẫu, chấm điểm hay thực thi code. Ví dụ theo API FreeRTOS gốc, single-core; quy tắc NVIC được giới hạn rõ cho Cortex-M4 khi cần. Đọc [báo cáo rà soát](interview/reports/freertos-review.json) để biết phạm vi kiểm chứng.

Bộ **Linear Algebra & Probability / Statistics** gồm 75 câu Đại số tuyến tính và 75 câu Xác suất thống kê, chia 10 nhóm, mỗi nhóm 15 câu. Tất cả là bài tính toán, nhập một kết quả số rồi bấm **Check** hoặc Enter. Chấp nhận số nguyên, số thập phân, ký hiệu khoa học và phân số như `-1/4`; dùng dấu chấm thập phân, không nhập đơn vị hoặc dấu phần trăm. Làm tròn ít nhất 6 chữ số sau dấu phẩy; sai số tuyệt đối tối đa `0.000001`. Mức độ được hiển thị bên dưới mỗi câu. Nội dung dùng tiếng Anh như các bộ hiện có. Dữ liệu và đáp án nằm trực tiếp trong [math.json](interview/data/questions/math.json), được giữ nguyên khi xuất lại; SQLite chỉ lưu metadata cho chủ đề này.

Bộ Toán đã được tăng độ khó: 135 câu trung cấp/nâng cao là bài nhiều bước, cần kết hợp kiến thức, xử lý ràng buộc hoặc suy luận điều kiện trước khi tính kết quả. 15 câu cơ bản giữ ngắn gọn. Chi tiết thay đổi và cách kiểm chứng nằm trong [báo cáo nâng độ khó](interview/reports/math-difficulty-review.json).
