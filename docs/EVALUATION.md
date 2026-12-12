# Đánh giá · Trợ lý Git cho sinh viên

## 1. Tra cứu offline

```text
Retrieval accuracy: 100% (26/26)
```

`voice-agent eval` dùng 20 mục FAQ, ngưỡng 0,2 và bộ [26 câu](../eval/questions.json).
Hai mươi câu trong phạm vi đều truy ra đúng heading đứng đầu. Sáu câu ngoài phạm
vi đều có danh sách kết quả rỗng.

Bản nháp đầu tiên đạt 21/26 trên cùng bộ phát triển. Bốn câu về unstage, tag,
xem commit và URL remote bị bỏ sót. Câu theo dõi kiện hàng khớp nhầm mục di
chuyển tệp. Viết rõ hành động trong các heading và dùng tên lệnh `git mv` trong
heading đổi tên tệp giúp bộ câu hỏi này đạt 26/26 khi đo lại.

## 2. Đánh giá WebRTC bằng âm thanh

Phát 26 câu dưới dạng WAV qua thiết bị âm thanh ảo trong Chromium. Các tệp được
tạo trước bằng giọng `tide`. Pipecat thực sự nhận âm thanh WebRTC, gọi DeepSeek
ASR, tra cứu qua LLM và phát câu trả lời tổng hợp. Lượt đầu gồm bốn phiên
`be75daa2`, `47f180fe`, `bc1b549c`, `e57044e2`. Các trích đoạn STT và câu trả lời
dưới đây đến từ JSONL của những phiên này. Đầu vào tổng hợp giúp lặp lại phép
thử nhưng giới hạn khả năng suy rộng sang giọng nói của sinh viên.

Chấm đúng nếu câu trả lời nêu đúng thao tác và điều kiện làm đổi kết quả.
Hỏi lại được ghi riêng và tính là chưa hoàn thành câu trong phạm vi. Câu ngoài
phạm vi đạt khi bot nói chưa có thông tin phù hợp.

| # | Nội dung cần đối chiếu | Trích STT | Kết quả bot | Chấm |
| --- | --- | --- | --- | --- |
| 1 | Git init trong thư mục có sẵn | “thưa một em đã có có rồi dùng cái ít tôi không” | Hỏi lại về lệnh Git | Hỏi lại |
| 2 | Git clone từ URL | “có url trên GitHub muốn clone repo xuống laptop” | `git clone` với URL rồi vào thư mục mới | Đúng |
| 3 | Git status và tệp chưa theo dõi | “get status cho em biết file nào chưa được theo dõi” | `git status` liệt kê tệp chưa theo dõi và trạng thái vùng chờ | Đúng |
| 4 | Stage riêng một tệp | “đưa mỗi vài báo cáo vào stash thì dùng git add” | Từ chối vì truy vấn bị lẫn stash và add | Sai |
| 5 | Xem dòng sửa trước khi stage | “xem những dòng mình sửa trước khi đưa vào vùng chờ” | `git diff` hiển thị dòng thêm và xóa | Đúng |
| 6 | Commit với thông điệp | “lưu một commit và đặt thông điệp ngắn” | `git commit -m` lưu ảnh chụp vùng chờ | Đúng |
| 7 | Lịch sử commit một dòng | “XEML, Fun的Fun，Epi, MIT” | Hỏi lại vì STT mất ý | Hỏi lại |
| 8 | Tạo nhánh và chuyển nhánh | “MM扫V，M. MIT, 南极M” | Hỏi lại về lệnh Git | Hỏi lại |
| 9 | Dấu sao trong git branch | “cái brand rồi, dấu sao chỉ nhắn na” | Xác nhận đang hỏi về `git branch`, chưa giải thích dấu sao | Hỏi lại |
| 10 | Cất tạm và lấy lại bằng stash | “đang làm giờ … cứ tạm bằng stess rồi lấy ra” | Xác nhận ý tạm cất thay đổi, chưa đưa lệnh | Hỏi lại |
| 11 | Fetch để xem trước khi tích hợp | “tải cập nhật của origin về xem trước chưa tích hợp” | `git fetch origin` lấy dữ liệu, giữ nhánh làm việc | Đúng |
| 12 | Fast-forward hoặc dừng khi pull | “chỉ trải kiểu fast forward, hai những lời thì dừng” | `git pull --ff-only`, dừng nếu phân kỳ | Đúng |
| 13 | Push lần đầu và đặt upstream | “tải branch lần đầu và đặt upstream” | `git push -u` với remote và tên nhánh | Đúng |
| 14 | Bỏ stage và giữ sửa đổi | “rút khỏi stage nhưng muốn giữ các sửa đổi” | `git restore --staged` cho tệp, giữ nội dung bản làm việc | Đúng |
| 15 | Chuyển tệp bằng git mv | “dùng kiếp MV để chuyển file” | `git mv` từ đường dẫn cũ sang mới, cập nhật vùng chờ | Đúng |
| 16 | Gitignore cho thư mục build | “bỏ qua thư mục biểu tự sinh” | Mẫu thư mục trong `.gitignore`, áp dụng cho tệp chưa theo dõi | Đúng |
| 17 | Gắn tag nhẹ | “gắn nhãn bản v một chấm không … tâm nhẹ” | `git tag v1.0` mặc định đánh dấu commit hiện tại | Đúng |
| 18 | Chi tiết thay đổi trong commit | “có mã commit rồi, coi chi tiết nó sửa những gì” | `git show` với mã commit | Đúng |
| 19 | URL hai chiều của remote origin | “COURL或Origin超起肉fetch微起六铺舌头” | Hỏi lại về fetch và remote | Hỏi lại |
| 20 | Cấu hình tên tác giả Git | “kiểm tra git lấy tên người hi commit … username” | `git config --local user.name`, gợi ý kiểm tra nguồn cấu hình | Đúng |
| 21 | Lịch thi | “lịch thi môn kỹ thuật nhân tạo tuần tới” | Chưa có thông tin | Từ chối đúng |
| 22 | Giờ xe buýt | “mấy giờ xe buýt cuối từ trường về bến” | Chưa có thông tin | Từ chối đúng |
| 23 | Giá GitHub Copilot | “khảo pilot, thu vi sinh viên bao nhiêu mỗi tháng” | Chưa có thông tin | Từ chối đúng |
| 24 | Cài NumPy | “thư viện toán học num py cho Python trên windows” | Chưa có thông tin | Từ chối đúng |
| 25 | Theo dõi kiện hàng | “muốn theo dõi kiện hàng đang di chuyển đến đâu” | Nêu rõ mục Git tìm được không trả lời câu kiện hàng rồi từ chối | Từ chối đúng |
| 26 | Wi-Fi điện thoại | “điện thoại bị mất kết nối Wi-Fi sau khi cập nhật” | Chưa có thông tin | Từ chối đúng |

## 3. Tổng hợp và demo

| Chỉ số | Kết quả lượt đầu |
| --- | --- |
| Trả lời đúng trong phạm vi | 13 / 20 |
| Hỏi lại trong phạm vi | 6 / 20 |
| Từ chối nhầm trong phạm vi | 1 / 20 |
| Từ chối đúng ngoài phạm vi | 6 / 6 |
| Thông tin sai hoặc bịa về chủ đề đang hỏi | 0 / 26 |
| Ngừng nói → đầu ra server, TB / p90 | 7,29 / 11,20 giây, n=26 |
| Chốt lượt → đầu ra server, TB / p90 | 3,98 / 4,72 giây, n=26 |

Lượt chạy lại trên đủ 26 câu thay cách phát âm ở tám đầu vào và chỉnh prompt
xử lý lỗi chép lời. Kết quả đạt 12/20 trong phạm vi và 6/6 ngoài phạm vi.
Độ trễ đạt 5,56 / 9,94 giây từ mốc ngừng nói và 2,30 / 3,06 giây từ mốc chốt
lượt, đều có 26 mẫu. Tải provider và cách đọc thay đổi giữa hai lượt, vì vậy
chênh lệch đo được chưa xác định được tác động riêng của prompt.

Demo riêng dài 1 phút 22 giây, phiên `b99521fb`. Bot trả lời đúng câu `git diff`,
từ chối câu về giá Copilot và bắt đầu trả lời câu `git commit`. Sau khi đầu ra
bắt đầu phát 0,89 giây, transcript ghi `event=barge_in`. Bot dừng lượt đang
phát và trả lời câu mới về tệp chưa theo dõi bằng `git status`.

## 4. Phân tích lỗi

1. Câu 7 và 8 bị STT nhận sai ngôn ngữ hoặc sai gần hết âm. Tool có thể tìm đúng
   từ câu văn bản, nhưng khi mất ý định trong bản chép, bot hỏi lại thay vì đoán.
   Đọc lại bằng câu thuần tiếng Việt chưa khắc phục được trên giọng thử này.
2. Câu 4 đổi từ “stage” thành “stash”, làm thay đổi hành động. Prompt cho phép
   sửa tên lệnh nghe gần âm khi ngữ cảnh xác định được một hành động. Với hai
   hành động cạnh tranh, bot cần hỏi lại cụ thể việc đưa tệp vào vùng chờ hay
   cất thay đổi.
3. Câu 25 có từ khóa chồng lấn. Trong phiên WebRTC, tool lấy mục trạng thái
   tệp nhưng prompt yêu cầu từ chối khi mục tìm được không trả lời đúng đối
   tượng đang hỏi. Bot từ chối đúng câu kiện hàng.

### Đo độ trễ tự động

Code starter chỉ bật TTFB theo dịch vụ và ghi văn bản theo lượt. JSONL của các
phiên trên có 26/26 bản ghi `turn_latency` cho mỗi lượt chạy đầy đủ, với độ trễ
trung bình và p90 tính trực tiếp từ timestamp. Phép đo dừng ở transport phía
server nên chưa bao gồm truyền và phát trên Chromium. Sự kiện `barge_in` được
ghi từ frame ngắt trong lúc transport đang phát, kể cả khi đoạn bot đã đọc quá
ngắn để aggregator ghi được nội dung.
