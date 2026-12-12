# CP1 — Chạy thử ngày 12/12/2026

## Kiểm tra offline bằng bàn phím

Chạy trong PowerShell tại thư mục dự án, không dùng mic, Groq hay Edge TTS.

```powershell
.\.venv312\Scripts\voice-agent.exe ask "Voice agent là gì?"
.\.venv312\Scripts\voice-agent.exe ask "VAD phát hiện giọng nói là gì?"
.\.venv312\Scripts\voice-agent.exe ask "Làm sao để giảm độ trễ?"
.\.venv312\Scripts\voice-agent.exe ask "Barge-in hay ngắt lời là gì?"
.\.venv312\Scripts\voice-agent.exe ask "Hôm nay giá vàng bao nhiêu?"
.\.venv312\Scripts\voice-agent.exe eval
```

Cả 5 lượt tra cứu đúng kỳ vọng. Bốn câu đầu trả về đúng mục FAQ ở vị trí
đầu tiên với điểm 1.00. Riêng câu đầu có ba mục cùng điểm 1.00, nên thứ tự
kết quả đáng lưu ý khi thay đổi tài liệu. Câu giá vàng trả về `found=false`.

Bộ mẫu `eval/questions.json` đạt **10/10 (100%)** gồm 8 câu trong phạm vi
và 2 câu ngoài phạm vi. Kết quả đo khả năng tra cứu tài liệu. Phần sinh
câu trả lời, phát âm thanh và nhận giọng nói nằm ngoài phép thử offline.

## Phiên trực tuyến đã chạy trước đó

Máy không có mic nên phiên này dùng bàn phím và phát loa trên Windows.
Python 3.12.10, Pipecat 1.18.0, FAQ mẫu 10 mục, Groq `openai/gpt-oss-120b`,
Edge TTS `vi-VN-HoaiMyNeural` ở tốc độ 1.0.

## Cách chạy lại trong PowerShell

```powershell
.\.venv312\Scripts\voice-agent.exe check --online
.\.venv312\Scripts\voice-agent.exe chat
```

Groq xác nhận key hợp lệ cho LLM. Nhập lần lượt các câu dưới đây, sau đó gõ
`/exit`. Phiên gốc lưu cục bộ ở
`logs/transcript-chat-e795661ac08241268530be2c6f03b605.jsonl`.

## Kết quả lần đầu

| Câu hỏi | Nội dung phản hồi đã đối chiếu FAQ | Phát âm thanh |
| --- | --- | --- |
| Voice agent là gì? | Nghe, hiểu, có thể gọi công cụ và trả lời bằng giọng nói | Không báo lỗi |
| VAD phát hiện giọng nói là gì? | Phân biệt tiếng nói và im lặng, giải thích Silero VAD và stop secs | Bị ngắt |
| Làm sao để giảm độ trễ? | Giảm stop secs, chọn model nhanh, giới hạn token, dùng TTS streaming và đặt server gần người dùng | Bị ngắt |
| Barge-in hay ngắt lời là gì? | Bot dừng nói để nghe người dùng chen ngang | Không báo lỗi |
| Hôm nay giá vàng bao nhiêu? | Thông báo tài liệu chưa có thông tin | Bị ngắt |

Cả 5 lượt có phản hồi chữ phù hợp. Lượt 5 do ứng dụng xử lý tại chỗ vì không
tìm thấy tài liệu. Edge báo `ConnectionClosedBeforeAudio` ở 3 lượt.
Ứng dụng chờ đọc xong mới nhận câu tiếp theo. Hai câu trả lời chứa Markdown.
Đã giới hạn câu trả lời ở hai câu văn nói và thêm tối đa hai lần thử lại khi
Edge ngắt kết nối trước khi có âm thanh. Kết quả phát dựa trên trạng thái
hàm phát của Windows, chưa xác nhận bằng tai.

## Kết quả thử lại

Khi phát lại nội dung từ phiên gốc, câu 5 phát xong không báo lỗi.
Câu 2 vẫn bị ngắt kết nối, câu 3 hết thời gian chờ. Khi chạy lại riêng hai
câu qua Groq sau khi đổi prompt, cả hai vẫn gặp đúng các lỗi đó
(phiên `f821c2ee0fcc482d8fe447b1a60aa5c4`). Tổng cộng 3/5 câu đã có ít nhất
một lần phát không báo lỗi. Chưa xác định được nguyên nhân kết nối thiếu ổn định.

## Kiểm thử giọng tổng hợp không cần mic

Chạy `.\.venv312\Scripts\python.exe -m voice_agent.synthetic` trong PowerShell.
Cần Internet và key Groq. Edge tạo 5 câu hỏi bằng giọng Nam Minh, lưu vào
`logs/cp1-synthetic/q1.wav` đến `q5.wav` và dùng lại khi chạy tiếp.
Whisper large v3 turbo nhận dạng tiếng Việt. Chỉ văn bản Whisper trả về được
dùng để tra FAQ. Khi tìm thấy tài liệu, Groq tạo câu trả lời. Nếu không,
ứng dụng từ chối tại chỗ. Edge tạo WAV giọng Hoài My trong cùng thư mục.
Các tệp và transcript nằm trên máy, không đưa vào Git.

Năm lượt chạy đồng thời. Đơn vị là giây. Tổng tính từ khi bắt đầu gửi WAV
đến khi nhận và giải mã hết câu trả lời, gồm thời gian thử lại. Không tính
tạo câu hỏi, phát loa hay đo độ trễ đến âm thanh đầu tiên. Dấu — là thiếu
kết quả do lỗi. Không dùng mic, VAD, WebRTC hay kiểm tra ngắt lời.

### Mốc ban đầu, không gợi ý

`logs/transcript-synthetic-cb2cacd433ea4ccdad7a2c89e85140dd.jsonl`

| Câu | Whisper nhận được | Nguồn | STT | Tra cứu và trả lời | TTS | Tổng |
|---|---|---|---:|---:|---:|---:|
| 1 | Voice A-Ren là gì? | local | 1.65 | 0.002 | 0.864 | 2.516 |
| 2 | V.A.R.E phát hiện giọng nói là gì? | Groq | 1.97 | 1.007 | 22.517 | 25.494 |
| 3 | Làm sao để giảm độ trễ? | Groq | 1.719 | 1.072 | — | — |
| 4 | Bà Kiên hay ngắt lời là gì? | Groq | 1.779 | 1.016 | 13.228 | 16.023 |
| 5 | Hôm nay giá vàng bao nhiêu? | local | 1.693 | 0.002 | 0.839 | 2.534 |

### Thử thêm gợi ý thuật ngữ

`logs/transcript-synthetic-d92cafec59f6444ca34e2e2dfaa27434.jsonl`

| Câu | Whisper nhận được | Nguồn | STT | Tra cứu và trả lời | TTS | Tổng |
|---|---|---|---:|---:|---:|---:|
| 1 | Voice A-Ren là gì? | local | 1.472 | 0.002 | 1.555 | 3.029 |
| 2 | VAD phát hiện giọng nói là gì? | Groq | 2.236 | 1.02 | 9.065 | 12.321 |
| 3 | TTS, Bộ phim, LLM. | local | 2.237 | 0.003 | 0.805 | 3.045 |
| 4 | Bà Kiên hay ngắt lời là gì? | Groq | 2.234 | 1.023 | 39.449 | 42.706 |
| 5 | Hôm nay giá vàng bao nhiêu? | local | 2.231 | 0.005 | 0.794 | 3.03 |

Lần đầu tạo được 4/5 tệp trả lời. Câu 3 hết thời gian chờ Edge.
Tạo lại riêng lời đáp gốc của câu 3 thành công sau 25,685 giây
(`synthetic-cb2cacd433ea4ccdad7a2c89e85140dd-3-retry.wav`). Câu 1 bị từ
chối nhầm và câu 2 không giải thích đúng VAD. Câu 4 trả lời được ý ngắt lời
nhưng lặp lại tên riêng nhận sai. Câu 5 được từ chối đúng.

Lần hai thêm gợi ý “Thuật ngữ: voice agent, VAD, STT, TTS, barge-in, Pipecat, LLM.”
Whisper nhận đúng VAD nhưng sai câu 3, dẫn đến từ chối nhầm. Đủ 5 tệp âm thanh
không có nghĩa là 5 câu trả lời đúng. Giữ cấu hình không gợi ý để tái hiện mốc đầu.

## Phạm vi kiểm tra

Ở chế độ mic, VAD xác định khoảng có tiếng nói, STT chuyển lời nói thành chữ.
LLM gọi công cụ `search_knowledge` để tìm tài liệu rồi tạo câu trả lời cho TTS đọc.
Trong `chat`, ứng dụng nhận chữ, tự tra cứu trước khi gọi Groq và gửi phản hồi
đến Edge. Câu hỏi về ngắt lời chỉ kiểm tra kiến thức.

Lệnh `run` dừng vì key Groq không dùng được cho OpenAI STT. Chưa kiểm tra
WebRTC tại `localhost:7860/client`, VAD, STT, gọi tool qua LLM hoặc ngắt lời thực tế.
Để làm phần này cần nguồn âm thanh đầu vào và dịch vụ STT có key tương ứng.
