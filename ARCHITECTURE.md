# Kiến trúc · Trợ lý Git cho sinh viên

## 1. Luồng hệ thống

Agent hỗ trợ sinh viên mới sử dụng Git trong repo bài lab. Phạm vi gồm khởi tạo và
sao chép repo, staging, commit, nhánh, đồng bộ remote, tag và cấu hình tác giả Git.
Học phí, lịch học, dịch vụ trả phí và hỗ trợ hệ điều hành nằm ngoài phạm vi.

```mermaid
flowchart LR
    A["Mic trình duyệt"] --> B["SmallWebRTC input"]
    B --> C["STT"]
    C --> D["Gom lượt người dùng<br/>Silero VAD + smart turn"]
    D --> E["LLM"]
    E <-->|search_knowledge| F[("20 mục FAQ Git")]
    E --> G["TTS"]
    G --> H["SmallWebRTC output"]
    H --> I["Loa hoặc tai nghe"]
    H --> J["Gom lượt trợ lý"]
    D -.-> L[("Transcript JSONL")]
    J -.-> L
    D -.-> M["TurnLatencyObserver"]
    H -.-> M
    M -.-> L
```

`voice-agent run` tạo tiến trình Pipecat. Khi client kết nối, `bot.py` khởi tạo các
service và đọc FAQ cho phiên đó. Hai bộ gom lượt dùng cùng `LLMContext`. Lời chào
cố định đi thẳng qua TTS. Một câu hỏi kiến thức đi qua LLM và tool trước khi bot
đọc câu trả lời. Khi client ngắt kết nối, runner hủy phiên.

## 2. Cấu hình chốt

| Thành phần | Provider hoặc model | Tham số |
| --- | --- | --- |
| Transport | Pipecat SmallWebRTC | Audio hai chiều tại `localhost:7860/client` |
| STT | DeepSeek `/v1/tools/asr` | Đoạn WAV chốt theo VAD, provider tự nhận ngôn ngữ |
| LLM | DeepSeek `deepseek-flash` | Tắt thinking trong adapter Pipecat, `LLM_TEMPERATURE=0.3`, `LLM_MAX_TOKENS=300` |
| TTS | DeepSeek `/v1/tools/tts` | `TTS_VOICE=stella`, PCM mono 16-bit 24 kHz, tốc độ 1,0 |
| Turn-taking | Silero VAD và chiến lược lượt mặc định của Pipecat | `VAD_STOP_SECS=1.0`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` |
| Knowledge base | [FAQ Git](knowledge/faq.md), 20 mục | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` |

`.env.example` chứa cấu hình đầy đủ. Cấu hình bài lab dùng một API key DeepSeek cho
ba dịch vụ. File `.env` chỉ lưu cục bộ. Các tham số cấu hình được kiểm tra ở
`config.py`. Lệnh `voice-agent check --online` kiểm tra truy cập endpoint của
provider. Phiên thoại kiểm tra quyền sử dụng thực tế của từng dịch vụ.

Pipecat lưu đoạn âm thanh theo VAD rồi gửi WAV qua multipart. LLM dùng
`DeepSeekLLMService` của Pipecat để gọi tool. TTS gửi từng câu sang endpoint
HTTP và chuyển ngay các phần PCM nhận được vào transport. API tự xác định
ngôn ngữ của âm thanh và văn bản. [DeepSeek API](https://api-docs.deepseek.com/)
· [Nhận dạng tiếng nói](https://api-docs.deepseek.com/guides/asr/)
· [Tổng hợp giọng nói](https://api-docs.deepseek.com/guides/tts/)

## 3. Grounding và dữ liệu ghi lại

- `knowledge.py` đọc heading cấp hai và đoạn trả lời. Nó bỏ dấu, lọc âm tiết
  phổ biến, so khớp unigram và bigram, rồi tính điểm IDF với trọng số 1,0 cho
  heading và 0,6 cho nội dung.
- `search_knowledge` trả về tối đa ba mục vượt ngưỡng. Prompt yêu cầu LLM giữ
  tên lệnh và điều kiện quan trọng trong truy vấn, dùng mục trả lời trực tiếp câu
  hỏi và từ chối khi kết quả rỗng hoặc chỉ trùng từ khóa. Chào hỏi và cảm ơn có
  thể trả lời trực tiếp. Câu mơ hồ được hỏi lại ngắn gọn.
- LLM quyết định gọi tool và chọn dữ liệu phù hợp dựa trên prompt. Điểm tra cứu
  đo độ khớp từ khóa nên câu có điểm cao vẫn cần được đối chiếu khi chấm grounding.
- JSONL ghi văn bản theo lượt, cờ `interrupted` của bot, lời chào, sự kiện
  `barge_in` và độ trễ. Terminal có truy vấn tra cứu và TTFB theo dịch vụ. Audio và API key
  nằm ngoài schema transcript. Chỉ trích đoạn đã rà thông tin cá nhân được đưa
  vào báo cáo.

## 4. Thí nghiệm tuning

Ba phiên phát lại cùng năm tệp WAV tiếng Việt tạo từ câu số 3, 5, 8, 14, 23
trong [bộ eval](eval/questions.json). Tệp đầu vào được tổng hợp trước bằng giọng
`tide` và phát theo thời gian thực vào transport thử nghiệm của Pipecat. Các phiên
chạy song song trên cùng máy Windows, Python 3.12.10 và Pipecat 1.18.0, giữ nguyên
STT, LLM, TTS và cấu hình mạng. STT, LLM, TTS và timestamp đều lấy từ lần chạy thật.
Cột tách lượt đếm câu có nhiều dòng văn bản người dùng trong JSONL. Từ chối đúng
được tính vào số câu đúng.

| Phiên | VAD stop | Ngừng nói → đầu ra TB / p90 | Chốt lượt → đầu ra TB / p90 | Tách lượt | Đúng / 5 |
| --- | ---: | --- | --- | ---: | ---: |
| tune-a | 0,2 s | 5,76 / 7,42 s, n=2 | 2,04 / 2,83 s, n=5 | 3 | 3 |
| tune-b | 0,6 s | 4,88 / 8,33 s, n=4 | 1,96 / 2,06 s, n=5 | 1 | 3 |
| tune-c | 1,0 s | 5,41 / 8,20 s, n=5 | 2,25 / 3,05 s, n=5 | 0 | 3 |

**Chọn C** vì giữ trọn năm lượt trên tập thử. Ở câu bỏ stage, C hỏi lại khi STT
khó hiểu, còn B hướng dẫn stage thêm. C chậm hơn B khoảng 0,30 giây theo mốc
chốt lượt, trên năm mẫu mỗi phiên. Các phiên song song chịu biến động mạng và
tải provider. Cột đầu tiên thiếu mẫu ở A và B khi các đoạn VAD và lượt thoại
không ghép được. Số đo trên không tính thời gian truyền và phát ở trình duyệt.
Pipecat cảnh báo cấu hình C có thời gian chờ STT mặc định sát ngưỡng VAD. Báo
cáo ghi nhận cảnh báo này khi chọn cấu hình theo số lượt trọn vẹn.

### Đo độ trễ tự động · bài nâng cao C

`TurnLatencyObserver` lấy thời điểm `UserStoppedSpeakingFrame` và
`BotStartedSpeakingFrame` trên đồng hồ pipeline. Khi có mốc VAD, observer còn
ước tính thời điểm người dùng ngừng nói bằng cách trừ khoảng yên lặng của VAD
khỏi thời điểm VAD phát sự kiện. Mỗi lượt được ghi ở lần phát tiếng đầu tiên, bỏ
qua lời chào và lượt bị bỏ dở trước khi có tiếng bot.

`voice-agent latency "logs/transcript-*.jsonl"` tính trung bình và p90 theo
phương pháp hạng gần nhất. Hai mốc báo cáo là ngừng nói đến đầu ra phía server
(ước tính) và chốt lượt đến đầu ra phía server. Khoảng từ đầu ra server đến tai
người nghe gồm truyền WebRTC và phát ở client. Khi so với ghi âm màn hình, nêu
rõ hai đầu đo và độ phân giải của video.

## 5. Hành vi khi có lỗi

| Tình huống | Hành vi |
| --- | --- |
| Câu ngoài FAQ hoặc chỉ trùng vài từ | Prompt yêu cầu từ chối lịch sự sau khi tra cứu. Eval offline kiểm tra cả câu ngoài phạm vi có từ khóa chồng lấn. |
| Câu hỏi mơ hồ | Prompt yêu cầu hỏi lại một câu ngắn. Chất lượng phụ thuộc vào văn bản STT. |
| Người dùng ngắt lời bot | Mặc định cho phép ngắt. Khi đặt `ALLOW_INTERRUPTIONS=false`, bộ gom lượt dùng `AlwaysUserMuteStrategy`. |
| API trả 401, 429 hoặc mất kết nối | `check --online` báo trạng thái kết nối và xác thực. Chẩn đoán lỗi trong phiên bằng log của service. |
| Người dùng im lặng | VAD và chiến lược lượt quyết định có câu để chuyển tiếp. Agent chỉ chủ động chào khi client sẵn sàng. |

## 6. Tái lập

```powershell
python -m pip install -e ".[dev]"
voice-agent check --online
voice-agent eval
voice-agent run
voice-agent latency "logs/transcript-*.jsonl"
```

Dùng Python 3.12 và Pipecat 1.18 cho lần tái lập này. Khi chạy lại tuning, lấy
các giá trị A, B, C trong bảng và giữ cùng đầu vào. Xem nguồn lệnh
Git dùng để biên soạn FAQ ở đầu [knowledge/faq.md](knowledge/faq.md).
