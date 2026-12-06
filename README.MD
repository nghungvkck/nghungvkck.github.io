# nghung-Blog

Xin chào, mình là Hưng. Đây là trang cá nhân và blog của mình, nơi ghi lại quá trình học tập, chia sẻ kiến thức về Trí tuệ nhân tạo, Học máy, Cơ sở dữ liệu và lập trình.

Blog cũng có góc ôn tập phỏng vấn để củng cố kiến thức và thực hành các câu lệnh thường dùng.

## Tính năng nổi bật

- **Tìm kiếm và lọc bài viết:** Tìm nhanh nội dung theo từ khóa và thẻ chủ đề.
- **Giao diện sáng/tối:** Chuyển đổi giao diện và ghi nhớ lựa chọn cho lần truy cập sau.
- **Hỗ trợ đọc bài:** Mục lục tự động, thanh tiến trình đọc và nút quay về đầu trang.
- **Hiển thị mã nguồn:** Tô màu cú pháp giúp các ví dụ lập trình dễ theo dõi.
- **Bình luận qua GitHub:** Trao đổi và đóng góp ý kiến ngay dưới bài viết.
- **Ôn tập phỏng vấn:** 687 câu hỏi và bài thực hành thuộc 5 chủ đề, hỗ trợ tự viết câu trả lời, đọc hiểu mã và luyện lệnh Docker.

## Ôn tập phỏng vấn

Mở [interview.html](interview.html) qua HTTP server hoặc GitHub Pages, sau đó chọn chủ đề:

| Chủ đề | Nội dung | Tổng số câu |
| --- | --- | ---: |
| Docker | 35 câu lý thuyết, 20 bài thực hành lệnh, 40 bài đọc mã Dockerfile/Compose/shell | 95 |
| Computer Vision | 60 câu tự luận về kiến trúc mô hình và thuật toán, 30 bài đọc mã OpenCV/PyTorch | 90 |
| AWS | 100 câu trắc nghiệm, 20 bài đọc và phân tích code Python/Boto3 | 120 |
| LLM & NLP | 151 câu tự luận, 50 bài đọc/sửa/hoàn thiện code thư viện | 201 |
| Data Science | 181 câu tự luận về thống kê, phân tích dữ liệu, Machine Learning, Deep Learning và NLP | 181 |
| **Tổng cộng** | | **687** |

Các bài code LLM sử dụng LangChain, LangGraph, Transformers, Datasets, PEFT, Sentence Transformers, tiktoken và spaCy. Câu hỏi Computer Vision tập trung vào xử lý ảnh, CNN, kiến trúc backbone, attention, phát hiện vật thể, phân đoạn ảnh và thuật toán huấn luyện.

Mỗi màn hình hiển thị một câu hỏi, có bảng số câu và nút Trước/Sau để điều hướng. Câu tự luận và đọc mã có ô tự viết, không có đáp án mẫu hay chấm điểm. Nội dung tự viết được giữ khi chuyển câu trong cùng chủ đề; chọn lại chủ đề hoặc tải lại trang sẽ xóa nội dung. Trang không lưu câu trả lời vào bộ nhớ trình duyệt hay máy chủ.

Bài lệnh Docker có nút **Check** và phản hồi đúng/sai. Câu trắc nghiệm AWS hiển thị kết quả ngay khi chọn đáp án. Mã nguồn và lệnh chỉ được hiển thị hoặc so sánh trong trình duyệt, không được thực thi.

## Dữ liệu câu hỏi

- [interview/database/interview.sqlite3](interview/database/interview.sqlite3): dữ liệu gốc của 527 câu hỏi trong 5 chủ đề.
- [interview/data/questions/](interview/data/questions/): JSON phục vụ website, gồm câu hỏi xuất từ SQLite và 160 bài thực hành biên soạn thêm. Các bài thực hành này được lưu trực tiếp trong JSON, không nằm trong SQLite.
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
rtk proxy node --test interview/tests/test_commands.mjs interview/tests/test_quiz.mjs
```

Các lệnh trên dùng `rtk` theo quy ước của dự án. Nếu máy chưa cài `rtk`, chạy trực tiếp phần lệnh bắt đầu từ `python3` hoặc `node`.
