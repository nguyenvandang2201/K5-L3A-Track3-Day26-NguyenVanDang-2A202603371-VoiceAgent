# Đánh giá · Trợ lý Git cho sinh viên

## 1. Tra cứu offline

Chạy `voice-agent eval` với 20 mục FAQ, `KB_MIN_SCORE=0.2` và bộ
[26 câu hỏi](../eval/questions.json). Điểm tính theo mục đứng đầu. Một câu
ngoài phạm vi đạt khi truy vấn trả về danh sách rỗng.

```text
Retrieval accuracy: 100% (26/26)
```

| Phạm vi | Đạt / tổng |
| --- | ---: |
| Trong phạm vi | 20 / 20 |
| Ngoài phạm vi | 6 / 6 |

Bản nháp đầu tiên trên cùng câu hỏi đạt 21/26. Bốn câu trong phạm vi bị bỏ sót
vì người hỏi dùng cách diễn đạt khác heading. Câu theo dõi kiện hàng khớp nhầm
với mục di chuyển tệp. Sửa heading để nhận ra cách nói thường gặp về unstage,
tag, xem commit và URL remote. Viết rõ mục đổi tên tệp bằng git mv để giảm điểm
cho câu kiện hàng. Kết quả 26/26 đo lại trên cùng bộ phát triển.

## 2. Đánh giá bằng giọng nói

**TODO sau phiên có âm thanh**. Hỏi đủ 26 câu trong cấu hình chốt. Có thể tách
thành nhiều phiên và ghi ID cùng thứ tự câu. Đọc các tên lệnh thành tiếng. Với
câu số 7 viết không dấu để thử offline, đọc theo tiếng Việt tự nhiên.

Chấm ý chính theo [FAQ Git](../knowledge/faq.md). Đánh dấu đúng khi bot nêu đúng
lệnh và các điều kiện làm đổi kết quả, đúng một phần khi thiếu chi tiết quan
trọng, sai khi nhầm lệnh hoặc bịa thông tin. Với câu ngoài phạm vi, đánh dấu từ
chối đúng khi agent nói rõ chưa có thông tin. Ghi lỗi STT khi cách nghe sai làm
thay đổi nghĩa của câu hỏi.

| # | Nội dung cần đối chiếu | STT nghe được | Kết quả bot | Chấm |
| --- | --- | --- | --- | --- |
| 1 | Git init trong thư mục có sẵn | — | — | — |
| 2 | Git clone từ URL | — | — | — |
| 3 | Git status và tệp chưa theo dõi | — | — | — |
| 4 | Stage riêng một tệp | — | — | — |
| 5 | Xem dòng sửa trước khi stage | — | — | — |
| 6 | Commit với thông điệp | — | — | — |
| 7 | Lịch sử commit một dòng | — | — | — |
| 8 | Tạo nhánh và chuyển nhánh | — | — | — |
| 9 | Dấu sao trong git branch | — | — | — |
| 10 | Cất tạm và lấy lại bằng stash | — | — | — |
| 11 | Fetch để xem trước khi tích hợp | — | — | — |
| 12 | Fast-forward hoặc dừng khi pull | — | — | — |
| 13 | Push lần đầu và đặt upstream | — | — | — |
| 14 | Bỏ stage và giữ sửa đổi | — | — | — |
| 15 | Chuyển tệp bằng git mv | — | — | — |
| 16 | Gitignore cho thư mục build | — | — | — |
| 17 | Gắn tag nhẹ | — | — | — |
| 18 | Chi tiết thay đổi trong commit | — | — | — |
| 19 | URL hai chiều của remote origin | — | — | — |
| 20 | Kiểm tra cấu hình tên tác giả | — | — | — |
| 21 | Lịch thi | — | — | — |
| 22 | Giờ xe buýt | — | — | — |
| 23 | Giá GitHub Copilot | — | — | — |
| 24 | Cài NumPy | — | — | — |
| 25 | Theo dõi kiện hàng | — | — | — |
| 26 | Wi-Fi điện thoại | — | — | — |

## 3. Tổng hợp phiên thoại

| Chỉ số | Giá trị |
| --- | --- |
| Câu trong phạm vi đúng hoàn toàn | Chờ phiên thật |
| Câu ngoài phạm vi từ chối đúng | Chờ phiên thật |
| Câu có thông tin bịa | Chờ phiên thật |
| Lỗi STT làm sai nghĩa câu hỏi | Chờ phiên thật |
| Độ trễ TB / p90 và số lượt có mẫu | Chờ phiên thật |
| Tình huống ngắt lời | Chờ phiên thật |

Dùng `voice-agent latency` với đúng các file JSONL của phiên đánh giá. Trích
dẫn một lượt trả lời đúng, một lượt từ chối và một lượt ngắt lời từ phiên thật.

## 4. Phân tích lỗi và phép đo tự động

Khi có transcript, đối chiếu từng lỗi từ câu nói sang STT, kết quả tra cứu, câu
trả lời và âm thanh. Xác định bước đầu tiên làm sai nghĩa. Ở phép thử offline,
câu ngoài chủ đề có từ vựng chồng lấn là trường hợp cần kiểm tra lại qua giọng
nói vì LLM có thể viết lại truy vấn.

Test của bài nâng cao C kiểm tra việc bỏ lời chào, loại lượt bỏ dở, lấy lần phát
tiếng đầu và tính trung bình, p90 từ nhiều transcript. Số đo trong test dùng
mốc thời gian định sẵn để kiểm tra phép tính. So sánh phép đo tự động với một
số lượt từ bản ghi màn hình sau khi có demo, ghi rõ mốc phía server và phía
người nghe.
