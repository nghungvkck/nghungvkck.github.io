# Ngân hàng câu hỏi phỏng vấn — bộ sưu tập 2026

Cơ sở dữ liệu lấy nội dung từ **10 PDF trong `sources/`**, mỗi PDF tương ứng một chủ đề. Dùng làm nguồn cho bài ôn tập, flashcard, chọn câu hỏi ngẫu nhiên và các bài phỏng vấn sau này.

Hiện có **1.682 câu hỏi/bài tập từ 741 trang PDF**: 1.387 mục có đáp án hoặc gợi ý (12 mục chưa đầy đủ), 260 bài Đại số tuyến tính thiếu đáp án trong tài liệu và 35 câu Docker đã xóa đáp án theo yêu cầu. Đáp án nguồn chưa được kiểm chứng. Thống kê hiện hành nằm trong `reports/import-report.json`.

**2026 là năm bộ sưu tập của blog**, không phải năm xuất bản của mọi PDF. Ví dụ tài liệu Đại số tuyến tính ghi phiên bản 2014; tài liệu Xác suất gồm đề thi 2008–2017. Câu hỏi, đáp án được giữ bằng tiếng Anh như tài liệu gốc.

## Cấu trúc thư mục

```text
interview/
├── README.md                 # Hướng dẫn và danh mục nguồn đã nhập
├── sources/                  # Đầu vào gốc
│   ├── catalog.json          # Khai báo chủ đề và file PDF cho bộ nhập
│   └── *.pdf
├── data/                     # Dữ liệu nội dung
│   ├── extracted/            # Văn bản/OCR từng trang, dùng làm cache
│   ├── questions/            # JSON câu hỏi–đáp án đã xử lý và index.json
│   └── overrides.json        # Chỉnh sửa, lời giải bổ sung cần giữ qua các lần build
├── database/                 # Khối lưu trữ SQLite
│   ├── schema.sql
│   └── interview.sqlite3
├── scripts/                  # Công cụ và phụ thuộc Python
│   ├── build.py
│   ├── query.py
│   ├── paths.py              # Đường dẫn dùng chung, độc lập thư mục chạy lệnh
│   └── requirements.txt
├── tests/
│   └── test_bank.py
└── reports/
    └── import-report.json    # Thống kê của lần build gần nhất
```

Luồng dữ liệu: `sources/` → `data/extracted/` → áp dụng `data/overrides.json` → `data/questions/`, `database/interview.sqlite3` và `reports/import-report.json`.

Khi bảo trì, thêm PDF và khai báo ở `sources/`; biên tập câu hỏi/đáp án trong `data/overrides.json`; sửa cách xử lý trong `scripts/`. Các JSON trong `data/questions/`, SQLite và báo cáo được sinh lại bằng lệnh build.

## Danh sách nguồn đã nhập

Cập nhật ngày **05/12/2026**. Các đường dẫn PDF bên dưới là nguồn thực tế đã dùng để tạo cơ sở dữ liệu; số câu là số mục được lưu, có thể gồm cả nhóm bài tập với nhiều câu con.

| PDF nguồn trong `sources/` | Chủ đề / ID | Số trang | Số câu | Có đáp án hoặc gợi ý | Ghi chú |
| --- | --- | ---: | ---: | ---: | --- |
| [AWS.pdf](sources/AWS.pdf) | AWS / `aws` | 37 | 250 | 250 | Bộ câu hỏi AWS |
| [CV.pdf](sources/CV.pdf) | Computer Vision / `computer-vision` | 25 | 140 | 140 | Gồm trắc nghiệm và tự luận |
| [DS.pdf](sources/DS.pdf) | Data Science / `data-science` | 165 | 431 | 431 | Có nhiều phần ML, DL, NLP, CV; có nội dung trùng các nguồn khác |
| [LLM.pdf](sources/LLM.pdf) | Large Language Models / `llm` | 127 | 151 | 151 | Language Models Interview Handbook |
| [Linalg_pdf.pdf](sources/Linalg_pdf.pdf) | Đại số tuyến tính / `linear-algebra` | 196 | 397 | 137 | 260 bài chưa có đáp án trong nguồn |
| [NLP.pdf](sources/NLP.pdf) | NLP / `nlp` | 23 | 98 | 98 | Tài liệu có tiêu đề Top 100 NLP Questions; trích được 98 mục, nguồn không có số Q47 và Q59 |
| [RL.pdf](sources/RL.pdf) | Reinforcement Learning / `reinforcement-learning` | 62 | 113 | 113 | 11 đáp án/gợi ý chưa đầy đủ |
| [docker.pdf](sources/docker.pdf) | Docker / `docker` | 21 | 35 | 0 | Chỉ giữ câu hỏi; đã xóa toàn bộ đáp án qua override |
| [oop.pdf](sources/oop.pdf) | OOP / `oop` | 14 | 25 | 25 | 1 đáp án chưa đầy đủ |
| [statistical_probability.pdf](sources/statistical_probability.pdf) | Xác suất và thống kê / `probability-statistics` | 71 | 42 | 42 | OCR; ghép nhóm câu hỏi và hướng dẫn chấm theo kỳ thi |
| **Tổng** | **10 nguồn / 10 chủ đề** | **741** | **1.682** | **1.387** | **12 đáp án/gợi ý chưa đầy đủ; 295 mục thiếu đáp án** |

Mỗi dòng tương ứng với `data/extracted/<ID>.json` và `data/questions/<ID>.json`. Thông tin nhận diện phiên bản PDF nằm trong bảng `sources` và trường `source` của JSON: `path`, `sha256`, `page_count`, `extraction_method`. Có thể dùng SHA-256 để phân biệt file đã nhập với một bản PDF cùng tên nhưng nội dung mới. Danh sách trên ghi nhận nguồn file cục bộ; chưa có danh mục URL tải gốc đầy đủ cho từng tài liệu.

## Khi thêm hoặc thay file câu hỏi

**Chép PDF vào `interview/sources/` chưa tự động nhập dữ liệu.** Bộ nhập đọc `sources/catalog.json` và đang dùng mô hình một PDF cho mỗi chủ đề. Danh sách nguồn trong code được nạp từ file này.

1. Đối chiếu bảng nguồn trên để xác định đây là nguồn mới hay bản cập nhật của nguồn đã có. Giữ tên và ID của các chủ đề hiện có nếu chỉ thay phiên bản PDF.
2. Với một chủ đề mới, đặt PDF vào `sources/` rồi thêm một đối tượng vào mảng `sources` của `sources/catalog.json` theo dạng `{"id": "topic-id", "name": "Tên chủ đề", "file": "ten_file.pdf"}`. Dùng ID riêng, ổn định, không trùng ID đã có. Tên file phân biệt chữ hoa/thường; `file` là tên PDF nằm trực tiếp trong `sources/`.
3. Kiểm tra cách trình bày PDF và bổ sung bộ tách câu hỏi–đáp án trong `scripts/build.py` nếu cần. Hiện có các bộ tách riêng cho RL, Đại số tuyến tính, OOP và Xác suất; các chủ đề khác dùng `parse_numbered`. Nhánh OCR hiện dành cho tài liệu Xác suất, nên PDF dạng ảnh mới cần được cấu hình thêm. Nếu thêm PDF thứ hai cho **cùng một chủ đề**, cần mở rộng ánh xạ nguồn trong bộ nhập trước, tránh dùng trùng ID làm ghi đè cache/JSON hiện có.
4. Chạy trích xuất và build trong môi trường đã cài `scripts/requirements.txt`:

   ```bash
   rtk proxy /tmp/nghung-interview-env/bin/python interview/scripts/build.py --extract --ocr
   ```

   Cache của nguồn không đổi sẽ được dùng lại; PDF thay đổi SHA-256 sẽ được trích xuất lại. Nếu chỉ sửa bộ tách câu trên văn bản đã lưu, chạy `rtk proxy python3 interview/scripts/build.py` là đủ. Nếu sửa cách lấy văn bản/OCR, xóa đúng cache của nguồn cần trích lại rồi chạy lệnh trên.
5. Kiểm tra `reports/import-report.json`, câu hỏi mẫu, lựa chọn trắc nghiệm, trang nguồn và việc ghép đáp án. Rà lại `data/overrides.json` khi thay PDF hoặc thay phân đoạn vì ID câu hỏi có thể thay đổi. Chạy các kiểm tra trong `tests/`; danh sách chủ đề được đối chiếu với catalog. Khi thêm nguồn, bổ sung kiểm tra định dạng hoặc số lượng mong đợi phù hợp.
6. Cập nhật **bảng nguồn trong README này**, ngày cập nhật, thống kê đầu tài liệu và phần giới thiệu nguồn trong README gốc. Ghi tên PDF, ID chủ đề, số trang, số câu, số mục có đáp án và các giới hạn trích xuất. Các file SQLite, JSON và báo cáo liên quan phải được tạo lại cùng đợt.

Khi biết nơi tải tài liệu, bổ sung URL gốc, tác giả/đơn vị phát hành và phiên bản/ngày xuất bản vào ghi chú nguồn. Không suy ra năm xuất bản từ năm bộ sưu tập.

## Các file chính

| File | Mục đích |
| --- | --- |
| `sources/catalog.json` | Nơi khai báo nguồn đầu vào, ID chủ đề và năm bộ sưu tập |
| `database/interview.sqlite3` | Cơ sở dữ liệu SQLite đã nạp dữ liệu, mở bằng DB Browser for SQLite hoặc Python |
| `data/questions/index.json` | Danh sách chủ đề, số câu và đường dẫn JSON cho blog tĩnh |
| `data/questions/<topic>.json` | Câu hỏi, lựa chọn, đáp án, nguồn và trạng thái của từng chủ đề |
| `data/extracted/<topic>.json` | Văn bản từng trang PDF; tài liệu Xác suất có thêm kết quả OCR, tọa độ và độ tin cậy |
| `database/schema.sql` | Cấu trúc bảng, chỉ mục tìm kiếm và view `question_bank` |
| `reports/import-report.json` | Số câu, số đáp án, số mục thiếu đáp án và nhóm trùng nội dung |
| `data/overrides.json` | Sửa nội dung hoặc bổ sung lời giải theo ID mà không sửa PDF gốc |
| `scripts/build.py` | Trích xuất PDF, ghép câu hỏi–đáp án và tạo lại SQLite/JSON |
| `scripts/query.py` | Công cụ đọc, tìm kiếm và chọn câu hỏi ngẫu nhiên |
| `scripts/paths.py` | Tập trung các đường dẫn dùng chung của công cụ |
| `scripts/requirements.txt` | Phụ thuộc chỉ cần khi trích xuất PDF/OCR |
| `tests/test_bank.py` | Kiểm tra bộ tách, dữ liệu và tính toàn vẹn nguồn |

Không cần chạy backend để giữ dữ liệu này trong blog. SQLite phục vụ quản lý dữ liệu và ứng dụng sau này; JavaScript trên website tĩnh có thể tải các JSON theo chủ đề.

## Đọc và tìm câu hỏi

### Làm bài trên website

Mở [trang Interview](../interview.html) qua HTTP hoặc GitHub Pages, bấm một chủ đề để xem toàn bộ câu hỏi theo thứ tự nguồn. Trang chỉ hiển thị câu hỏi, không có chức năng làm bài trắc nghiệm hoặc chấm điểm. Hiện chỉ kết nối chủ đề Docker; các chủ đề khác tạm ngắt khỏi giao diện nhưng vẫn giữ dữ liệu.

Giao diện nằm trong `../js/interview.js` và `../css/interview.css`. Danh sách chủ đề được giới hạn bởi `ENABLED_TOPIC_IDS` trong JavaScript. Câu hỏi được tải từ JSON của chủ đề khi bấm chọn, bao gồm cả câu chưa có đáp án.

### Tra cứu bằng dòng lệnh

Chạy từ thư mục gốc của dự án; chỉ cần Python 3 có SQLite/FTS5:

```bash
rtk proxy python3 interview/scripts/query.py --topics
rtk proxy python3 interview/scripts/query.py --topic docker --limit 5
rtk proxy python3 interview/scripts/query.py --search "attention" --topic llm
rtk proxy python3 interview/scripts/query.py --topic nlp --answered-only --sample --limit 10
rtk proxy python3 interview/scripts/query.py --ready-only --limit 10
```

Lệnh trả JSON, bao gồm đáp án. Khi xây màn hình làm bài sau này, cần tách dữ liệu đề và đáp án ở lớp phục vụ bài thi.

Ví dụ truy vấn SQLite:

```sql
-- Đọc câu hỏi và đáp án theo chủ đề.
SELECT id, source_label, question, answer, answer_status,
       source_path, page_start, page_end
FROM question_bank
WHERE topic_id = 'docker'
ORDER BY ordinal;

-- Lấy 10 câu để luyện tập; đáp án nguồn vẫn cần kiểm tra.
SELECT id, question, answer
FROM question_bank
WHERE topic_id = 'llm' AND answer IS NOT NULL
ORDER BY random()
LIMIT 10;

-- Chỉ dùng dữ liệu đã duyệt cho bài chấm điểm chính thức.
SELECT * FROM question_bank WHERE ready_for_assessment = 1;

-- Những câu cần bổ sung lời giải.
SELECT id, source_label, source_path, page_start
FROM question_bank WHERE answer_status = 'missing';

-- Tìm nội dung trùng, vẫn giữ từng bản để truy được nguồn.
SELECT content_hash, COUNT(*) AS occurrences
FROM questions GROUP BY content_hash HAVING COUNT(*) > 1;
```

## Cấu trúc và trạng thái nội dung

- `topics`: 10 chủ đề, kèm năm bộ sưu tập.
- `sources`: đường dẫn PDF, SHA-256, số trang và phương pháp trích xuất.
- `source_pages`: văn bản từng trang để đối chiếu và trích xuất lại.
- `questions`: ID, số câu trong PDF (`source_label`), phần/chương, nội dung, loại câu hỏi, trang nguồn và ghi chú kiểm tra.
- `answers`: đáp án, giải thích, nguồn gốc, trang chứa đáp án và trạng thái.
- `choices`: lựa chọn trắc nghiệm. `is_correct = NULL` nghĩa là chưa suy ra được khóa rõ ràng; không tương đương với sai.
- `question_search`: tìm kiếm toàn văn FTS5 cho câu hỏi và đáp án.
- `question_bank`: view nối câu hỏi, đáp án và nguồn PDF.

Các ID như `docker-0001` được tái tạo giống nhau khi nguồn và bộ trích xuất không thay đổi. Nếu thay PDF hoặc thay cách phân đoạn câu hỏi, phải kiểm tra lại ID và `data/overrides.json` trước khi di chuyển dữ liệu bài thi đã lưu.

Trạng thái đáp án:

| Giá trị | Ý nghĩa |
| --- | --- |
| `source_unverified` | Có đáp án trích từ PDF, chưa xác minh tính đúng hoặc độ cập nhật |
| `incomplete` | Tài liệu chỉ có gợi ý, đoạn trả lời chưa hoàn chỉnh hoặc chỉ dẫn tới code ngoài tài liệu |
| `missing` | Không có lời giải văn bản ghép được; không có dòng tương ứng trong bảng `answers` |
| `verified` | Đáp án đã được người biên tập kiểm chứng |

`review_status` của câu hỏi bắt đầu là `needs_review`. Một câu chỉ có `ready_for_assessment = 1` khi `review_status = reviewed` **và** `answer_status = verified`. Bản nhập đầu tiên chưa tự đánh dấu câu nào đủ điều kiện chấm điểm.

Các giới hạn cần biết khi biên tập:

- Đại số tuyến tính: sách chỉ cung cấp đáp án cho một số bài tập số lẻ. Các bài còn lại vẫn được lưu, với đáp án thiếu; cần bổ sung lời giải riêng. Ma trận và phân số có thể bị mất bố cục khi trích PDF.
- Xác suất: giữ nguyên nhóm câu hỏi lớn và các câu con có chung ngữ cảnh. Ghép đề với hướng dẫn chấm theo kỳ thi và số câu. OCR có thể đọc sai công thức, sơ đồ và bảng; luôn đối chiếu trang PDF trước khi dùng để chấm bài.
- OOP: một số đoạn đáp án nằm trước câu hỏi trong thứ tự văn bản PDF. Bộ nhập có ánh xạ riêng theo trang để tránh ghép nhầm. Đáp án phụ thuộc ngôn ngữ lập trình cần được diễn đạt rõ hơn trước khi dùng.
- AWS, NLP và các bộ câu hỏi khác có thể chứa đáp án cũ hoặc sai. Việc có đáp án trong PDF không đồng nghĩa với đáp án được xác minh cho năm 2026.
- Một số câu trong tài liệu DS/NLP chỉ có hình minh họa thay cho đáp án văn bản. Các đáp án ảnh đã đọc và chép lại được lưu trong `data/overrides.json`, có ghi chú và trang nguồn riêng.
- Giữ nguyên các lần xuất hiện câu hỏi trùng giữa tài liệu. `content_hash` giúp tìm bản trùng văn bản sau khi chuẩn hóa; không phát hiện mọi câu trùng ý.

`page_start`, `page_end` là số trang **PDF tính từ 1**, có thể khác số trang in trên sách. `answer_page_start`, `answer_page_end` trong JSON là vị trí riêng của lời giải. Có thể mở PDF bằng hậu tố `#page=N` để đối chiếu.

## Bổ sung, sửa và duyệt đáp án

Không sửa trực tiếp SQLite hoặc JSON sinh ra nếu muốn giữ sửa đổi qua lần build tiếp theo. Thêm override theo ID vào `data/overrides.json`:

```json
{
  "docker-0001": {
    "answer": "Nội dung lời giải đã biên tập...",
    "answer_origin": "editorial",
    "answer_status": "verified",
    "review_status": "reviewed",
    "review_notes": "Đã kiểm tra với tài liệu chính thức; ghi nguồn, ngày và người duyệt tại đây."
  }
}
```

Chỉ đặt `verified` và `reviewed` sau khi kiểm chứng. Ví dụ trên minh họa định dạng, không phải yêu cầu duyệt tự động. Khi thay đáp án, JSON vẫn lưu `source_answer` để đối chiếu đáp án gốc; văn bản nguồn luôn còn trong `data/extracted/` và `source_pages`. Để xóa đáp án khỏi dữ liệu câu hỏi, đặt `"answer": null` trong override; bộ build sẽ bỏ cả `source_answer`, lời giải thích, khóa đúng của lựa chọn và đáp án trong `raw_text`, đồng thời đặt trạng thái `missing`. PDF và cache nguồn vẫn được giữ để đối chiếu.

Tạo lại cơ sở dữ liệu từ bản trích xuất đã lưu, không cần thư viện bên ngoài:

```bash
rtk proxy python3 interview/scripts/build.py
rtk proxy python3 -m unittest discover -s interview/tests -p 'test_*.py'
```

Nếu PDF thay đổi hoặc thêm quy tắc trích xuất, cài công cụ trong môi trường riêng rồi chạy:

```bash
rtk proxy python3 -m venv /tmp/nghung-interview-env
rtk proxy /tmp/nghung-interview-env/bin/python -m pip install -r interview/scripts/requirements.txt
rtk proxy /tmp/nghung-interview-env/bin/python interview/scripts/build.py --extract --ocr
```

Bộ nhập dùng cache theo SHA-256. Muốn chạy lại trích xuất một PDF không đổi, xóa đúng file cache `data/extracted/<topic>.json` của chủ đề đó trước. Không xóa PDF gốc. Kiểm tra lại `reports/import-report.json`, các trường nguồn và các override sau khi build.

OCR lưu sau từng trang. Nếu bị ngắt, chạy lại lệnh `--extract --ocr` để tiếp tục phần còn lại; công cụ không build cơ sở dữ liệu từ cache đang dở.
