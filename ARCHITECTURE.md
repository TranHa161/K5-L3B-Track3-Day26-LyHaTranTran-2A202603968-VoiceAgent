# An — Trợ lý nộp bài Lab Day 26

## 1. Luồng hỏi đáp

An giúp học viên tra cứu hạn nộp, quy định làm nhóm, video demo và tiêu chí
đánh giá. An không có quyền truy cập LMS để xác nhận đã nộp hay gia hạn.

- Khi chạy `voice-agent chat`, người dùng gõ câu hỏi. Ứng dụng gọi
  `search_knowledge`, chuyển câu hỏi có kết quả cho Groq rồi dùng Edge đọc
  câu trả lời. Windows phát toàn bộ WAV sau khi tổng hợp xong.
- Trong CP4, thay bàn phím bằng WAV tổng hợp và Whisper. Mã đo dừng ở gói
  âm thanh đầu tiên do Edge trả về. Không mở mic hay phát loa.
- Chế độ `run` dùng WebRTC, Silero VAD và Groq Whisper. Bot tra nguyên
  câu nhận dạng và đọc đáp án FAQ có điểm cao nhất nếu đạt ngưỡng.
  Khi không có kết quả, LLM có thể gọi công cụ tra cứu với cách diễn đạt khác.
  Phiên mic ngày 12/12 đã nhận đúng câu hỏi về LMS nhưng truy vấn rút gọn
  không tìm thấy đáp án. Cách tra nguyên câu đã qua kiểm thử ở mức văn bản.

## 2. Cấu hình chốt

| Thành phần | Cấu hình | Lý do |
| --- | --- | --- |
| Đầu vào CP4 | Edge Nam Minh, WAV mono 24 kHz, Groq Whisper large v3 turbo, tiếng Việt | Mỗi ngưỡng nhận cùng dữ liệu âm thanh |
| LLM | Groq `openai/gpt-oss-120b`, temperature 0,3, tối đa 300 token | Dùng cấu hình CP1, giữ cố định khi đổi ngưỡng |
| TTS | Edge `vi-VN-HoaiMyNeural`, tốc độ 1,0 | Đọc tiếng Việt, không cần key TTS riêng |
| VAD của chế độ mic | Silero, ngưỡng 0,7, chờ 0,2 giây, cho phép ngắt lời | Giữ mặc định, chưa có số đo VAD |
| Tra cứu | [20 mục FAQ](knowledge/faq.md), `KB_TOP_K=3`, `KB_MIN_SCORE=0.24` | Kết quả đối chiếu ở mục 4 |

## 3. Giới hạn câu trả lời

Nguồn gồm SUBMISSION.md, RULES.md, CHECKPOINTS.md và RUBRIC.md. Trong
chế độ mic, system prompt yêu cầu gọi công cụ trước câu hỏi kiến thức,
hỏi lại khi mơ hồ và chỉ trả lời theo tài liệu. Với chat và CP4, ứng dụng
tự tra cứu trước. Nếu không tìm thấy, ứng dụng trả lời thiếu thông tin
tại chỗ, bỏ qua LLM. Khi có kết quả, LLM chỉ được dùng dữ liệu trả về.
CP4 yêu cầu một câu tối đa 22 từ và báo lỗi nếu Groq không trả lời.

Transcript và thời gian đo nằm trong `logs/` trên máy. Không ghi key vào
nhật ký thử nghiệm. Chỉ dùng câu hỏi mẫu không có thông tin cá nhân.
Không đưa âm thanh, transcript gốc hay `.env` vào Git.

## 4. Thí nghiệm tuning

Chỉ thay đổi `KB_MIN_SCORE`. Mốc ban đầu là cấu hình Groq và Edge của CP3.
Mỗi ngưỡng chạy toàn bộ [36 câu](eval/questions.json) và 5 tệp giọng tổng hợp.
Các lượt âm thanh chạy tuần tự, luân phiên ngưỡng chạy đầu tiên theo câu.
Thứ tự câu là hạn nộp, số người trong nhóm, thời lượng video, mua dung lượng
Google Drive và thời tiết Hà Nội. Hai câu cuối cần từ chối.

Đồng hồ bắt đầu khi gửi tệp đã thu sẵn sang Whisper và dừng ở gói âm thanh
Edge đầu tiên có dữ liệu. TTFB gồm mạng, STT, tra cứu, LLM nếu có và thời
gian thử lại. Không bao gồm tạo câu hỏi, VAD, giải mã hay phát loa.
Không có người nói trực tiếp nên số lần bị cắt lời không đo được.

### Kết quả ngày 12/12/2026

| Ngưỡng | Tra cứu đúng | Nội dung đúng sau STT | Nhận âm thanh | TTFB trung bình (giây) | Số lần bị cắt lời |
| --- | ---: | ---: | ---: | ---: | --- |
| 0.20 | 35/36 | 5/5 | 4/5 | 17.273 | Không đo |
| 0.24 | 36/36 | 5/5 | 4/5 | 5.926 | Không đo |
| 0.40 | 28/36 | 3/5 | 5/5 | 5.672 | Không đo |

TTFB từng câu, đơn vị giây. Nguồn là nhật ký cục bộ
`logs/cp4/run-5ece1d6e69174b91a78cab994f87c07d.jsonl`.

| Ngưỡng | Hạn nộp | Nhóm | Video | Drive | Thời tiết |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.20 | Lỗi Edge | 14.451 | 41.010 | 12.088 | 1.544 |
| 0.24 | Lỗi Edge | 12.826 | 7.178 | 2.010 | 1.692 |
| 0.40 | 21.165 | 1.712 | 1.999 | 1.679 | 1.804 |

Whisper nhận đúng cả 15 lượt. Điểm nội dung được chấm trên văn bản trả lời
theo các ý 23 giờ 59, nhóm 2–3 người, video 1–2 phút và hai lần từ chối.
Ở 0.20, tra cứu nhầm câu Drive nhưng LLM vẫn từ chối đúng. Ở 0.40, ứng dụng
từ chối nhầm hai câu về nhóm và video, do đó bỏ qua cả hai lượt gọi LLM.

Hai lượt hỏi hạn nộp ở 0.20 và 0.24 gặp `ConnectionClosedBeforeAudio` sau
ba lần gọi Edge. Cả hai có đáp án chữ đúng. TTFB trung bình chỉ tính lượt
có âm thanh. Lệnh trả mã 1 để báo hai lỗi này. Lượt video ở 0.20 mất
41,010 giây do phải gọi Edge ba lần. Số mẫu ít và số lần thử lại khác nhau
nên không thể quy chênh lệch tốc độ cho riêng ngưỡng.

### Quyết định

Chọn **KB_MIN_SCORE=0.24** trong `.env` và `.env.example`. Câu mua dung lượng
Drive có điểm 0,2389 nên bị loại, còn câu về số người đạt 0,2447 nên được giữ.
Khoảng cách nhỏ và ngưỡng được chọn trên chính bộ 36 câu này. Cần kiểm tra
lại khi đổi FAQ hoặc gặp cách diễn đạt mới. Giảm thời gian chờ VAD có thể
giúp phản hồi sớm nhưng dễ cắt lời người nói đang ngập ngừng. Thử nghiệm
này giữ nguyên VAD và không dùng kết quả TTFB để chọn thời gian chờ.

## 5. Xử lý tình huống bất thường

| Tình huống | Cách xử lý và phạm vi đã kiểm tra |
| --- | --- |
| Ngoài tài liệu | Từ chối khi không có kết quả. Đã kiểm tra 8 câu chữ ngoài phạm vi. |
| STT nhận sai | CP1 ghi nhận lỗi tên tiếng Anh. Chế độ mic có hướng dẫn hỏi lại, đường tự động vẫn dùng nguyên văn bản nhận được. |
| Người dùng chen ngang | Chế độ mic cho phép ngắt lời. Trong CP5, Silero phát hiện giọng chen ngang trên tệp phát lại sau 704 ms kể từ đầu tệp. Phiên mic dd50e3e9 ghi nhận ngắt lời, xem docs/EVALUATION.md. |
| Lỗi dịch vụ | Chat đọc mục đầu nếu Groq lỗi. CP4 ghi lỗi thay vì dùng câu dự phòng, cho phép tối đa ba lần gọi Edge. Chưa thử riêng mã 401 và 429. |
| Im lặng | Chat bỏ qua dòng trắng. Chưa đo phản ứng khi mic im lặng lâu. |

## 6. Chạy lại

Máy Windows 11 AMD64, Python 3.12.10, Pipecat 1.18.0, edge-tts 7.4.2.
Groq và Edge chạy qua Internet. Không đo riêng băng thông mạng.
Chạy từ thư mục dự án trong PowerShell với cấu hình Groq và Edge của README.

```powershell
.\.venv312\Scripts\python.exe -m voice_agent.tuning --offline
.\.venv312\Scripts\python.exe -m voice_agent.tuning
```

Lệnh đầu chỉ đánh giá tra cứu. Lệnh sau cần key Groq, dùng lại 5 WAV trong
`logs/cp4/` nếu có và tạo nhật ký `run-*.jsonl` mới. Nếu đổi nội dung câu hỏi,
hãy dùng thư mục bộ nhớ đệm mới để tránh phát lại câu cũ.
