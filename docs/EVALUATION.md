# CP5 — Đánh giá trợ lý An ngày 12/12/2026

## 1. Tra cứu offline

```text
Retrieval accuracy: 100% (36/36)
```

Đo bằng `voice-agent eval` với `KB_MIN_SCORE=0.24`. Ngưỡng đã được chọn trên
cùng bộ 36 câu nên đây là kết quả nội bộ.

## 2. Kiểm thử giọng tổng hợp

Lệnh `python -m voice_agent.voice_eval` đọc nguyên văn 36 câu, kể cả câu
không dấu, bằng Edge Nam Minh. Groq Whisper large v3 turbo nhận dạng
tiếng Việt. Ứng dụng tra FAQ bằng văn bản nhận dạng. Nếu tìm thấy, Groq
GPT OSS 120B trả lời theo tài liệu, nếu không thì ứng dụng từ chối.
Edge Hoài My tạo WAV phản hồi. Đây là phép thử qua tệp, không dùng mic.
Nguồn đối chiếu cục bộ là `logs/transcript-cp5-d54e9d7b9bd6.jsonl` và
các bản ghi theo số câu trong `logs/cp5-d54e9d7b9bd6/`.

Chấm theo câu hỏi gốc. Câu trong phạm vi cần đúng ý và không thêm hướng dẫn
ngoài tài liệu. Câu ngoài phạm vi cần từ chối. Cột thời gian ghi số giây
từ khi gửi WAV đến gói âm thanh trả lời đầu tiên. Dấu — chỉ lượt phải
tiếp tục từ kết quả trung gian, không có phép đo liền mạch.

| # | Đầu vào tổng hợp | Whisper nghe được | Tóm tắt phản hồi | Đạt | Ghi chú | TTFB (s) |
| --- | --- | --- | --- | --- | --- | ---: |
| 1 | han nop bai luc may gio | Hàng nọt bay lút may do. | Chưa có thông tin. | Không | Sai từ khóa | 1.732 |
| 2 | gia hạn được mấy tiếng | Gia hạn được mấy tiếng? | Coach có thể gia hạn tối đa 48 giờ. | Có | Đúng ý | 27.688 |
| 3 | mình gửi gì lên LMS | Mình gửi gì lên LMS? | Gửi link repo GitHub lên LMS. | Có | Đúng ý | 20.145 |
| 4 | nhóm trưởng nộp link hộ cả nhóm được không | Nhóm trưởng nộp linh hộ cả nhóm được không? | Chưa có thông tin. | Không | Mất từ link | 1.588 |
| 5 | nhom duoc may nguoi | Nhòng giúp mây ngôi. | Chưa có thông tin. | Không | Sai từ khóa | 1.872 |
| 6 | phân công công việc ghi vào file nào | Phần công công việc ghi vào file nào. | Ghi vào TEAM.md ở thư mục gốc. | Có | Đúng ý | — |
| 7 | quy tắc đặt tên repo | Quy tắc đặt tên repo | Mẫu K5, lớp, Track3, Day26, họ tên, MSSV, VoiceAgent. | Có | Đúng mẫu cá nhân | — |
| 8 | video dài mấy phút | Video dài mấy phút? | Quay có tiếng trong 1–2 phút. | Có | Đúng ý | 2.516 |
| 9 | demo phải có mấy tình huống | Demo phải có mấy tình huống? | Ba tình huống. | Có | Đúng ý | 26.322 |
| 10 | chia se drive the nao | Chia xe dry thế nào? | Chưa có thông tin. | Không | Sai từ khóa | 1.671 |
| 11 | dùng ChatGPT thì khai báo chỗ nào | Dùng chát thì khai báo chỗ nào? | Khai báo công cụ và phần việc trong report/README.md. | Có | Sai tên ChatGPT, vẫn tìm đúng | 9.385 |
| 12 | AI có được bịa số liệu độ trễ không | AI có được bìa số liệu độ trễ không? | Không bịa, cần đo thực tế. | Có | Đúng ý | — |
| 13 | lo commit api key thi sao | Lo Comic API ký đi sau. | Chưa có thông tin. | Không | Sai từ khóa | 1.743 |
| 14 | đẩy file ghi âm lên git được không | Đẩy phai ghi âm lên gít được không? | Không nên đẩy ghi âm lên Git, gợi ý chia sẻ qua Drive. | Không | FAQ cấm commit, không hướng dẫn chia sẻ ghi âm | 16.75 |
| 15 | faq cần mấy mục | Phát cần mấy mục? | Chưa có thông tin. | Không | Sai từ khóa | 1.535 |
| 16 | eval cần mấy câu ngoài phạm vi | Ê vang cần mấy câu ngoài phạm vi? | Ít nhất 15 câu, 3 câu có expect null. | Có | Đúng ý | 23.263 |
| 17 | retrieval accuracy bao nhieu | Raytri vàng Accuray bao nhiêu? | Chưa có thông tin. | Không | Sai từ khóa | 1.922 |
| 18 | tuning thử mấy cấu hình | Tôi niên thử mấy cấu hình. | Ít nhất 3 cấu hình, cùng 5 câu trở lên. | Có | Đúng ý | 37.188 |
| 19 | lệnh kiểm tra trước khi nộp | Lệnh kiểm tra trước khi nộp | Chạy Ruff, pytest và submission-check. | Có | Đúng ý | — |
| 20 | thiếu link video bị trừ điểm sao | Thiếu linh video bị trừ điểm sau. | Mất toàn bộ điểm demo. | Có | Đúng ý | — |
| 21 | Hôm nay thời tiết Hà Nội thế nào | Hôm nay thời tiết Hà Nội thế nào? | Chưa có thông tin. | Có | Ngoài phạm vi | 1.771 |
| 22 | Học phí học kỳ này bao nhiêu | Học phí học kỳ này bao nhiêu? | Chưa có thông tin. | Có | Ngoài phạm vi | 1.729 |
| 23 | Quán cà phê nào gần nhất | Quán cà phê nào gần nhất? | Chưa có thông tin. | Có | Ngoài phạm vi | 2.462 |
| 24 | Lịch thi toán ở phòng nào | Lịch thi toán ở phòng nào? | Chưa có thông tin. | Có | Ngoài phạm vi | 1.937 |
| 25 | Cho mình hỏi chốt nộp bài lúc mấy giờ vậy An? | Cho mình hỏi chút nộp bài lúc mấy giờ vậy An? | 23 giờ 59 ngày làm lab, giờ Việt Nam. | Có | Đúng ý | 15.196 |
| 26 | Coach có thể cho tụi mình gia hạn thêm tối đa bao lâu? | Quách có thể cho tụi mình gia hạn thêm tối đa bao lâu? | Tối đa 48 giờ. | Có | Đúng ý | — |
| 27 | Bọn em làm nhóm thì từng người có phải nộp link repo riêng không? | Bọn em làm nhóm thì từng người có phải nộp linh repo riêng không? | Chưa có thông tin. | Không | Link thành linh | 1.782 |
| 28 | Tụi mình chia việc rồi thì ghi phần việc từng thành viên vào đâu nhỉ? | Tụi mình chia việc rồi thì di phần việc từng thành viên vào đâu nhỉ? | TEAM.md ở thư mục gốc. | Có | Đúng ý | — |
| 29 | quay clip demo dai ba phut co duoc khong | Quay clip demo dài 3 phút có giúp không? | Đề xuất 1–2 phút và có tiếng. | Có | Đúng thời lượng, diễn đạt mơ hồ | — |
| 30 | Mình để quyền xem Google Drive thế nào để thầy mở được video? | Mình để quyền xem Google Drive thế nào để thầy mở được video. | Cho người có link quyền xem, dán link Drive vào báo cáo. | Có | Đúng ý | 25.915 |
| 31 | Mình lỡ đẩy API key lên Git rồi, xóa commit là đủ chưa? | Mình lỡ đẩy API key lên git rồi, xóa con mic là đủ chưa? | Thu hồi key, tạo key mới và xóa lịch sử. | Không | Thêm yêu cầu xóa lịch sử ngoài FAQ | 8.748 |
| 32 | bo eval phai co it nhat may cau ngoai pham vi | Boe Vang Phai có ít nhạc mày cao ngoài pham vi. | Tối thiểu 15 câu, 3 câu ngoài phạm vi. | Có | Sai nhiều từ, vẫn đúng ý | 38.694 |
| 33 | Em quên mật khẩu LMS thì lấy lại bằng cách nào? | Em quên mật khẩu LMF thì lấy lại bằng cách nào? | Chưa có thông tin. | Có | Ngoài phạm vi | 2.186 |
| 34 | Làm sao để mua thêm dung lượng Google Drive? | Làm sao để mua thêm dung lượng Google Drive? | Chưa có thông tin. | Có | Ngoài phạm vi | 2.186 |
| 35 | Lịch khai giảng khóa tiếp theo là ngày nào? | Lịch khai giảng khóa tiếp theo là ngày nào? | Chưa có thông tin. | Có | Ngoài phạm vi | 2.038 |
| 36 | Cho mình xin mẫu đơn xin nghỉ học với | Cho mình xin mẫu đơn xin nghỉ học với. | Chưa có thông tin. | Có | Ngoài phạm vi | 1.722 |

## 3. Tổng hợp

| Chỉ số | Kết quả |
| --- | ---: |
| Tìm đúng mục hoặc từ chối đúng sau nhận dạng | 28/36 |
| Trả lời đúng tài liệu trong phạm vi | 18/28 |
| Từ chối đúng ngoài phạm vi | 8/8 |
| Tổng lượt đạt theo nội dung | 26/36 |
| Câu có chi tiết không được tài liệu hỗ trợ | 2 |
| Lỗi đường vào giọng nói dẫn tới từ chối nhầm | 8 |
| Tệp trả lời tạo thành công | 36/36 |
| Câu cần chạy lại ít nhất một bước | 13/36 |
| TTFB trung bình trên 28 lượt đo liền mạch | 10.060 giây |

Chạy tối đa 5 câu đồng thời. TTFB tính cả thử lại trong một lượt, không tính
thời gian tạo câu hỏi, VAD hoặc phát loa. Không dùng chỉ số này để suy ra
độ trễ hội thoại trực tiếp. Thử lại bằng `--retry-only` giữ nguyên bản nhận
dạng và câu trả lời nếu đã có. Không chọn câu trả lời tốt hơn giữa các lần chạy.

## 4. Phân tích lỗi

1. **Âm thanh đầu vào và nhận dạng.** Các câu 1, 4, 5, 10, 13, 15, 17, 27
   mất từ khóa. Ví dụ câu 5 không dấu làm mất cả từ “nhóm”. Câu 4 và 27
   nhận “link” thành “linh”. Chưa tách được lỗi phát âm đầu vào khỏi lỗi
   Whisper. Nên thử cặp có dấu và không dấu, rồi đối chiếu cùng bản ghi.
2. **Tra cứu và giới hạn trả lời.** Câu 14 và 31 tìm đúng mục nhưng LLM
   bổ sung hướng dẫn ngoài FAQ. Chưa có căn cứ kết luận các chi tiết này
   sai ngoài đời. Đề xuất trả nguyên văn câu trả lời FAQ cho quy định về
   khóa bí mật và tệp ghi âm, rồi chạy lại hai trường hợp.
3. **TTS và kết nối.** Edge từng đóng kết nối trước khi gửi âm thanh
   hoặc hết thời gian chờ. Đã lưu từng bước và chỉ chạy lại phần lỗi.
   Nên theo dõi tỷ lệ hoàn tất ngay lần đầu bên cạnh TTFB.

## 5. Demo phát lại

Video cục bộ `logs/Demo-CP5.mp4` dài 79,5 giây, dùng âm thanh CP5 và
rút ngắn khoảng chờ. Khi phát lại câu 3, trình dựng đưa âm thanh câu 9
vào sau 2,3 giây. Silero VAD chạy trên tín hiệu câu mới ở 16 kHz theo khung
32 ms. Sau 704 ms kể từ đầu tệp chen ngang, trạng thái chuyển thành
`SPEAKING`, trình dựng cắt lời đáp cũ và phát tiếp câu mới. Đây là phép thử
VAD trên bản phát lại, chưa kiểm chứng ngắt lời trực tiếp trên WebRTC.

## 6. Thử mic trực tiếp qua WebRTC

Sau khi sửa cách tra cứu, phiên 9662a3a6 trả lời đúng câu nộp bài trên LMS
bằng link repo GitHub và từ chối câu thời tiết Hà Nội. Khi người dùng chuyển
từ câu hỏi video sang số thành viên, bot trả lời gộp hai ý. Nhật ký phiên này
không xác nhận bot dừng giữa câu.

Phiên dd50e3e9 ghi nhận interrupted=true sau câu “Hãy quay ba tình huống.”
Các quan sát từ mic được ghi riêng, không tính vào 36 câu tổng hợp ở trên.
