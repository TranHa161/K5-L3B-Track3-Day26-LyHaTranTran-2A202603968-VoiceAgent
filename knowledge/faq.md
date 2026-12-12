# Trợ lý nộp bài Lab Day 26

Nguồn nội bộ gồm [hướng dẫn nộp bài](../SUBMISSION.md), [quy định](../RULES.md),
[các checkpoint](../CHECKPOINTS.md) và [tiêu chí chấm](../RUBRIC.md).
Phạm vi chỉ gồm bài thực hành Voice Agent Day 26.

## Hạn nộp bài là mấy giờ theo giờ Việt Nam?

Hạn nộp là 23 giờ 59 phút ngày làm lab, theo giờ Việt Nam.

## Ai được gia hạn khi nộp muộn và tối đa bao lâu?

Coach có thể gia hạn tối đa 48 giờ. Bạn cần hỏi coach để biết mình có được gia hạn hay không.

## Cần gửi gì lên LMS để nộp bài?

Bạn gửi đường dẫn đến repo GitHub của mình trên LMS. Nếu chưa gửi link trên LMS, bạn vẫn được tính là chưa nộp.

## Làm nhóm thì ai phải nộp link repo?

Mỗi thành viên tự gửi cùng một đường dẫn repo nhóm lên LMS. Chỉ nhóm trưởng gửi thì các bạn còn lại vẫn thiếu lượt nộp.

## Một nhóm được có bao nhiêu thành viên?

Bạn có thể làm cá nhân hoặc lập nhóm hai đến ba người. Cả nhóm dùng chung một repo.

## Ghi phân công công việc của từng thành viên ở đâu?

Nếu làm nhóm, hãy điền tên thành viên và phần việc của từng người vào tệp TEAM.md ở thư mục gốc.

## Đặt tên repo GitHub theo mẫu nào?

Sau khi fork, hãy đổi tên repo theo mẫu `K5-<L3A/L3B>-Track3-Day26-HoTen-MSSV-VoiceAgent`. Nếu làm nhóm, thay phần họ tên và mã số sinh viên bằng tên nhóm. Viết tên không dấu, không khoảng trắng.

## Video demo dài bao nhiêu phút và có cần âm thanh không?

Hãy quay màn hình có tiếng trong một đến hai phút.

## Video demo cần quay những tình huống nào?

Hãy quay ba tình huống. Bot trả lời đúng theo tài liệu, từ chối câu ngoài phạm vi và dừng nói khi bạn ngắt lời.

## Chia sẻ video Google Drive và dán link vào đâu?

Tải video lên Google Drive, bật quyền xem cho bất kỳ ai có đường liên kết rồi dán link dạng https://drive.google.com/file/d/... vào report/README.md. Mở thử trong cửa sổ ẩn danh để kiểm tra quyền xem.

## Khai báo sử dụng AI như ChatGPT ở đâu?

Trong mục khai báo sử dụng AI của report/README.md, ghi tên công cụ và phần việc đã dùng công cụ đó. Bạn cần giải thích được phần mình nộp.

## Có được dùng AI tạo số liệu độ trễ và transcript không?

Bạn phải đo độ trễ và lưu hội thoại từ lần chạy thật. Không dùng AI để bịa số liệu, transcript hoặc kết quả đánh giá. Chỉ trích đoạn hội thoại đã bỏ thông tin cá nhân vào docs/EVALUATION.md.

## Lưu API key ở đâu và xử lý thế nào khi lỡ commit key?

Chỉ giữ khóa trong tệp .env trên máy. Nếu đã đẩy khóa lên Git, hãy thu hồi ngay tại nhà cung cấp. Xóa commit thôi chưa đủ.

## Có được commit file ghi âm hoặc video vào repo không?

Không đưa tệp ghi âm hay video vào Git. Hãy chia sẻ video demo qua Google Drive.

## Knowledge base FAQ tối thiểu bao nhiêu mục?

Tệp knowledge/faq.md cần ít nhất 15 mục. Mỗi mục mở đầu bằng hai dấu thăng và câu hỏi, phía dưới là câu trả lời dựa trên tài liệu.

## Bộ câu hỏi eval cần bao nhiêu câu ngoài phạm vi?

Tệp eval/questions.json cần ít nhất 15 câu, trong đó tối thiểu 3 câu ngoài phạm vi có giá trị expect là null.

## Độ chính xác tra cứu retrieval accuracy phải đạt bao nhiêu phần trăm?

Chạy voice-agent eval để đo khả năng tìm đúng mục tài liệu. Kết quả cần đạt ít nhất 80 phần trăm.

## Tuning phải thử bao nhiêu cấu hình và câu hỏi?

Hãy thử ít nhất ba cấu hình với cùng một bộ từ năm câu hỏi trở lên. Ghi bảng kết quả và lý do chọn cấu hình ở mục 4 trong ARCHITECTURE.md.

## Chạy lệnh nào để kiểm tra trước khi nộp bài?

Chạy ruff check . và pytest -q để kiểm tra mã nguồn, sau đó chạy voice-agent submission-check. Bạn vẫn cần tự kiểm tra tên repo, quyền xem video và việc nộp trên LMS.

## Thiếu link video hoặc video không mở được bị trừ điểm thế nào?

Bạn sẽ nhận 0 điểm ở mục demo end-to-end nếu thiếu đường dẫn video hoặc người chấm không mở được video.
