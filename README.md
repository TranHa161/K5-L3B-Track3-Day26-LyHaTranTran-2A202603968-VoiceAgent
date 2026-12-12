# Day 26 — Multimodal 2: Voice Agent hỏi đáp

Track 3A / 3B · Voice model & agent

| | |
| --- | --- |
| Hình thức | **Cá nhân** hoặc **nhóm 2–3 người** |
| Thời lượng | 4 giờ |
| Deadline | **23h59 ngày làm lab (GMT+7)**, coach có thể gia hạn tối đa 48 giờ |
| Nộp bài | **Mỗi cá nhân** tự nộp link repo lên LMS, kể cả khi làm nhóm |

Tài liệu: [Checkpoints](CHECKPOINTS.md) · [Hướng dẫn nộp](SUBMISSION.md) ·
[Tiêu chí chấm](RUBRIC.md) · [Quy định](RULES.md) · [Thông tin nhóm](TEAM.md)

## Mục tiêu

Xây dựng một **voice agent hỏi đáp bằng tiếng Việt** chạy thời gian thực trên trình duyệt:

- nghe người dùng nói (STT), hiểu câu hỏi, trả lời bằng giọng nói (TTS);
- chỉ trả lời dựa trên **knowledge base** của bạn qua tool `search_knowledge` — không bịa;
- từ chối lịch sự khi câu hỏi nằm ngoài tài liệu;
- tinh chỉnh được giọng, model, độ trễ, ngắt lời bằng file `.env`, không cần sửa code.

Framework: [Pipecat](https://github.com/pipecat-ai/pipecat) (mã nguồn mở, Python). Lý do chọn và
so sánh với các lựa chọn khác: [`docs/01-framework-choice.md`](docs/01-framework-choice.md).

### Bức tranh tổng thể

```mermaid
flowchart LR
    MIC(["🎙️ Người dùng nói"]) --> VAD["⏱️ VAD<br/>đã nói xong chưa?"]
    VAD --> STT["📝 STT<br/>giọng nói → chữ"]
    STT --> LLM["🧠 LLM<br/>suy nghĩ + trả lời"]
    LLM --> TTS["🗣️ TTS<br/>chữ → giọng nói"]
    TTS --> SPK(["🔊 Người dùng nghe"])
    LLM <-->|"tool<br/>search_knowledge"| KB[("📚 knowledge/faq.md")]
    LLM -.->|"ghi lượt"| LOG[("logs/transcript-*.jsonl")]

    classDef io fill:#e3f2fd,stroke:#1e88e5,color:#0d47a1
    classDef ai fill:#ede7f6,stroke:#5e35b1,color:#311b92
    classDef data fill:#fff8e1,stroke:#f9a825,color:#5d4037
    class MIC,SPK io
    class VAD,STT,LLM,TTS ai
    class KB,LOG data
```

Âm thanh đi qua trình duyệt (WebRTC, `localhost:7860/client`) vào pipeline Pipecat. Bạn chỉ
cần sửa **`.env`** (tham số) và **`knowledge/faq.md`** (kiến thức).

### Một lượt hỏi đáp diễn ra thế nào

```mermaid
sequenceDiagram
    autonumber
    actor U as 🧑 Người dùng
    participant V as VAD
    participant S as STT
    participant L as LLM
    participant K as 📚 Knowledge base
    participant T as TTS

    U->>V: "Thư viện mở cửa mấy giờ?"
    Note over V: chờ im lặng VAD_STOP_SECS (0.2s)
    V->>S: đoạn âm thanh
    S->>L: "thư viện mở cửa mấy giờ"
    L->>K: search_knowledge("giờ mở cửa thư viện")
    K-->>L: found=true · "8h–21h các ngày trong tuần"
    L->>T: "Thư viện mở từ 8 giờ sáng đến 9 giờ tối."
    T-->>U: 🔊 phát giọng nói
    Note over U,T: Câu ngoài tài liệu → found=false → "Xin lỗi, mình chưa có thông tin này."
```

> Ví dụ đã điền đầy đủ (domain *Thư viện trường*) để tham khảo khi làm bài:
> [`docs/examples/`](docs/examples/README.md)

## 1. Cài đặt (≈ 5 phút)

Yêu cầu Python 3.11–3.14, trình duyệt Chrome/Edge có micro, và **một OpenAI API key**.

macOS / Linux (bash):

```bash
git clone https://github.com/VinUni-AI20k/K5-L3-Track3-Day26-Voice-Agent.git
cd K5-L3-Track3-Day26-Voice-Agent
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
cp .env.example .env
```

Windows (PowerShell):

```powershell
git clone https://github.com/VinUni-AI20k/K5-L3-Track3-Day26-Voice-Agent.git
cd K5-L3-Track3-Day26-Voice-Agent
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
```

Nếu PowerShell chặn `Activate.ps1`, chạy `Set-ExecutionPolicy -Scope Process RemoteSigned` rồi kích hoạt lại.

Mở `.env`, thay `OPENAI_API_KEY=sk-replace_me` bằng key thật. Các giá trị khác giữ mặc định.

Kiểm tra:

```bash
pytest -q                     # offline
voice-agent check --online    # validate .env + gọi thử API xác nhận key (không tốn token)
```

## 2. Chạy (≈ 1 phút)

```bash
voice-agent run
```

Mở <http://localhost:7860/client>, bấm **Connect**, cho phép micro và nói thử:
*"Voice agent là gì?"*, *"Làm sao để giảm độ trễ?"*, *"Giá vàng hôm nay bao nhiêu?"*.

Transcript mỗi phiên được ghi tại `logs/transcript-<session>.jsonl`. Log terminal in
`TTFB` của STT/LLM/TTS — dùng để điền bảng latency.

Lệnh offline hữu ích (không cần mic, không gọi API):

```bash
voice-agent ask "độ trễ là gì"     # xem tool search_knowledge trả gì
voice-agent eval                   # retrieval accuracy trên eval/questions.json
```

## 3. Tuỳ chỉnh bằng `.env`

| Nhóm | Biến | Ý nghĩa |
| --- | --- | --- |
| Agent | `AGENT_NAME`, `AGENT_PERSONA`, `AGENT_GREETING`, `AGENT_LANGUAGE` | Tên, tính cách, câu chào, ngôn ngữ |
| Kiến thức | `KNOWLEDGE_PATH`, `KB_TOP_K`, `KB_MIN_SCORE` | File tài liệu, số kết quả, ngưỡng "tìm thấy" |
| LLM | `LLM_PROVIDER` (`openai`/`anthropic`), `LLM_MODEL`, `LLM_BASE_URL`, `LLM_TEMPERATURE`, `LLM_MAX_TOKENS` | `LLM_BASE_URL` dùng cho endpoint tương thích OpenAI (Groq, OpenRouter, Ollama…) |
| STT | `STT_PROVIDER` (`openai`/`deepgram`), `STT_MODEL` | Nhận dạng giọng nói |
| TTS | `TTS_PROVIDER` (`openai`/`cartesia`), `TTS_MODEL`, `TTS_VOICE`, `TTS_SPEED`, `TTS_INSTRUCTIONS` | Giọng đọc |
| Turn-taking | `VAD_STOP_SECS`, `VAD_CONFIDENCE`, `ALLOW_INTERRUPTIONS` | Khi nào coi là nói xong, có cho ngắt lời không |

Cách chỉnh từng tham số và trade-off: [`docs/02-tuning.md`](docs/02-tuning.md).
Mọi giá trị được kiểm tra khi khởi động; sai sẽ báo lỗi rõ ràng thay vì chạy lỗi giữa chừng.

## 4. Cấu trúc repo

```text
src/voice_agent/
├── config.py      # đọc + validate .env (không import Pipecat)
├── knowledge.py   # parse knowledge/faq.md, tìm kiếm từ khoá có IDF, bỏ dấu tiếng Việt
├── tools.py       # tool search_knowledge cho function calling
├── prompts.py     # system prompt cho voice (ngắn, không markdown, bắt buộc grounding)
├── services.py    # factory STT / LLM / TTS / VAD theo provider
├── bot.py         # pipeline Pipecat + transcript
├── evaluation.py  # đánh giá retrieval offline
└── cli.py         # voice-agent check | ask | eval | run | submission-check
knowledge/faq.md   # tài liệu — bạn thay bằng domain của mình
eval/questions.json
ARCHITECTURE.md    # bạn hoàn thiện
docs/EVALUATION.md # bạn hoàn thiện
report/README.md   # bạn điền: link video demo, khai báo dùng AI
TEAM.md            # bạn điền nếu làm nhóm
CHECKPOINTS.md     # lộ trình CP1–CP5
SUBMISSION.md      # cách đặt tên và nộp bài
RUBRIC.md          # tiêu chí chấm
RULES.md           # quy định
```

## 5. Bài tập

Làm cá nhân hoặc nhóm 2–3 người. Fork repo rồi **đổi tên** theo mẫu:

- Cá nhân: `K5-<L3A/L3B>-Track3-Day26-HoTen-MSSV-VoiceAgent`
- Nhóm: `K5-<L3A/L3B>-Track3-Day26-TenNhom-VoiceAgent`

Chi tiết từng checkpoint (thời gian, sản phẩm, cách tự kiểm tra): [`CHECKPOINTS.md`](CHECKPOINTS.md).

```mermaid
flowchart LR
    A["① Chạy baseline<br/><i>voice-agent run</i>"] --> B["② Chọn domain<br/><i>knowledge/faq.md ≥ 15 mục</i>"]
    B --> C["③ Bộ đánh giá<br/><i>eval ≥ 15 câu · ≥ 80%</i>"]
    C --> D["④ Tuning<br/><i>≥ 3 cấu hình, đo latency</i>"]
    D --> E["⑤ Đánh giá bằng giọng<br/><i>docs/EVALUATION.md</i>"]
    E --> F{"voice-agent<br/>submission-check"}
    F -->|"✓ tất cả đạt"| G(["📦 Nộp: repo + video demo"])
    F -->|"✗ còn mục chưa đạt"| B
    E -.->|"cộng điểm"| H["⑥ Nâng cao<br/><i>docs/advanced/</i>"]

    classDef step fill:#e8f5e9,stroke:#43a047,color:#1b5e20
    classDef gate fill:#fff3e0,stroke:#fb8c00,color:#e65100
    classDef done fill:#e3f2fd,stroke:#1e88e5,color:#0d47a1
    class A,B,C,D,E step
    class F gate
    class G,H done
```

1. **CP1 — Chạy baseline.** Cài đặt, chạy, hỏi 5 câu. Ghi lại vấn đề quan sát được.
2. **CP2 — Chọn domain.** Thay `knowledge/faq.md` bằng tài liệu thật của một domain (quy chế học vụ,
   FAQ sản phẩm, hướng dẫn thủ tục…), **tối thiểu 15 mục**. Đổi `AGENT_NAME`,
   `AGENT_PERSONA`, `AGENT_GREETING` cho phù hợp.
3. **CP3 — Bộ đánh giá.** Viết lại `eval/questions.json`: tối thiểu 15 câu, trong đó ít nhất 3 câu ngoài
   phạm vi (`"expect": null`). Diễn đạt khác với heading (đồng nghĩa, không dấu, văn nói).
   `voice-agent eval` phải đạt ≥ 80%.
4. **CP4 — Tuning.** Thử ít nhất 3 cấu hình (VAD, model, voice, max tokens…). Đo latency và chất lượng,
   ghi vào `ARCHITECTURE.md` mục 4.
5. **CP5 — Đánh giá end-to-end và nộp bài.** Hỏi bằng giọng nói đủ bộ câu hỏi, điền
   `docs/EVALUATION.md` từ transcript trong `logs/`, quay video demo.
6. **Nâng cao (chọn ≥ 1, cộng điểm).** Xem [`docs/advanced/`](docs/advanced/).

`pytest` và CI sẽ fail nếu knowledge base sai định dạng, eval không khớp KB, hoặc có key
trong repo. Đây là điều kiện tối thiểu, không phải toàn bộ điểm.

## 6. Nộp bài

```bash
ruff check . && pytest -q
voice-agent submission-check
```

`submission-check` kiểm tra: `ARCHITECTURE.md` và `docs/EVALUATION.md` không còn `TODO`,
KB ≥ 15 mục, eval ≥ 15 câu (≥ 3 ngoài phạm vi), retrieval ≥ 80%, `report/README.md` có link
video Google Drive, `.env` không bị commit.

Cần nộp:

1. Video demo 1–2 phút (màn hình + tiếng) gồm một câu trả lời đúng, một câu ngoài phạm vi bị từ
   chối và một lần ngắt lời bot. Tải lên Google Drive, dán link vào `report/README.md`.
2. **Mỗi cá nhân** tự nộp link repo (CI xanh) lên LMS trước **23h59 ngày làm lab (GMT+7)**.

**Không** commit `.env`, API key, file ghi âm. Transcript chỉ đưa trích đoạn vào `EVALUATION.md`.

Hướng dẫn đầy đủ và checklist: [`SUBMISSION.md`](SUBMISSION.md).

## Tiêu chí chấm

100 điểm bắt buộc và tối đa 10 điểm bonus, tổng điểm không quá 100. Bảng điểm, bằng chứng cần có
và các lỗi bị trừ điểm: [`RUBRIC.md`](RUBRIC.md).

## Xử lý sự cố

| Triệu chứng | Cách xử lý |
| --- | --- |
| `voice-agent check --online` báo thiếu key / bị từ chối | Sửa `.env`, không để `sk-replace_me`; kiểm tra key còn credit |
| Trang mở được nhưng không nghe thấy gì | Cho phép micro; dùng `localhost` (không dùng IP) vì WebRTC cần secure context |
| Bot cắt lời khi bạn ngập ngừng | Tăng `VAD_STOP_SECS` dần từ mặc định 0.2 (thử 0.6–1.0) |
| Bot tự ngắt vì nghe tiếng loa của chính nó | Dùng tai nghe, hoặc `ALLOW_INTERRUPTIONS=false` |
| Bot nói "chưa có thông tin" với câu có trong tài liệu | `voice-agent ask "<câu>"` để xem điểm; hạ `KB_MIN_SCORE` hoặc thêm từ khoá vào heading |
| Lỗi 401 / 429 | Key sai hoặc hết quota |
| Cài `onnxruntime` lỗi | Dùng Python 3.11–3.13 |

## Gõ câu hỏi và nghe Edge TTS trên Windows

Chạy `voice-agent chat` sau khi cài dự án. Gõ `/exit` để thoát.
Dùng các giá trị sau trong `.env` với key Groq riêng.

```dotenv
OPENAI_API_KEY=gsk_replace_me
LLM_PROVIDER=openai
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL=openai/gpt-oss-120b
TTS_PROVIDER=edge
TTS_MODEL=
TTS_VOICE=vi-VN-HoaiMyNeural
TTS_SPEED=1.0
```

Mỗi câu được tra cứu độc lập. Khi tìm thấy kết quả, ứng dụng gửi câu hỏi và
các đoạn liên quan đến Groq, rồi gửi câu trả lời đến Microsoft để đọc.
Transcript lưu trong `logs/`. Edge cần Internet, không cần key riêng.
Có thể đổi giọng sang `vi-VN-NamMinhNeural`. Lệnh `run` dùng mic vẫn cần
cấu hình STT. Với khóa Groq (gsk_) trong OPENAI_API_KEY, dùng
`STT_PROVIDER=openai` và `STT_MODEL=whisper-large-v3-turbo` để chạy Groq Whisper.

## CP2 — An, trợ lý hướng dẫn nộp bài Lab Day 26

An tra cứu [20 mục FAQ](knowledge/faq.md) về thời hạn, nộp trên LMS, làm nhóm,
video demo và tiêu chí chấm. Quy định chỉ áp dụng cho lab này. An không có
quyền xác nhận trạng thái nộp bài hay phê duyệt gia hạn. Khi tài liệu thiếu
thông tin, An cần nói rõ để tránh hướng dẫn sai.

Thử offline bằng `voice-agent ask "mình gửi gì lên LMS"` và
`voice-agent ask "thời tiết Hà Nội"`. Câu đầu tìm đúng mục gửi link repo,
câu sau trả về `found=false`. Tiêu đề dùng cụm “gửi gì lên LMS” giúp phân biệt
với câu hỏi về người nộp trong nhóm. Sau khi sửa tiêu đề, `voice-agent eval`
đạt 24/24 trên bộ kiểm tra nội bộ, gồm 4 câu ngoài phạm vi.

Chế độ `chat` dùng FAQ mới. Lệnh `python -m voice_agent.synthetic` vẫn dùng
[FAQ mẫu CP1](knowledge/cp1.md) để chạy lại năm câu thử giọng ban đầu.

## CP3 — Đánh giá tra cứu offline

Chạy `voice-agent eval` với [bộ 36 câu](eval/questions.json). Trên Windows,
có thể chạy trực tiếp `.\.venv312\Scripts\voice-agent.exe eval` trong PowerShell.
Bộ này giữ 24 câu ở CP2 và thêm 12 câu, gồm cách nói tự nhiên, cách viết
không dấu và câu ngoài phạm vi dùng từ khóa gần với FAQ.

| Nhóm | Đúng | Tỷ lệ |
| --- | ---: | ---: |
| Trong phạm vi, bao phủ 20 mục FAQ | 28/28 | 100% |
| Ngoài phạm vi | 7/8 | 87,5% |
| Tổng | 35/36 | 97,2% |

Một lượt đúng khi tiêu đề đứng đầu trùng với `expect`. Với `expect: null`,
hệ thống phải trả về danh sách rỗng. Tỷ lệ này chỉ đo tra cứu, chưa đo chất
lượng nhận dạng giọng nói hoặc nội dung trả lời của LLM.

Ở `KB_MIN_SCORE=0.2`, mục đạt điểm từ 0,2 trở lên có thể được trả về.
Câu “Làm sao để mua thêm dung lượng Google Drive?” đạt 0,24 ở mục chia sẻ
video nên bị nhận nhầm. Tài liệu chỉ hướng dẫn cấp quyền xem và gửi liên kết.
Giữ nguyên ngưỡng này làm mốc CP3. Khi tăng ngưỡng, cần kiểm tra cả những câu
đúng có điểm thấp để tránh bỏ sót câu hỏi hợp lệ.

## CP4 — So sánh ngưỡng tìm kiếm

Cấu hình đã chọn là `KB_MIN_SCORE=0.24`. Xem [số đo và giới hạn](ARCHITECTURE.md#4-thí-nghiệm-tuning).
Chạy `python -m voice_agent.tuning --offline` để đối chiếu ba ngưỡng trên
36 câu. Bỏ `--offline` để chạy thêm 15 lượt giọng tổng hợp qua Groq và Edge.

## CP5 — Đánh giá bằng giọng tổng hợp

Trên Windows, sau khi cấu hình Groq và Edge theo hướng dẫn
`chat`, chạy `python -m voice_agent.voice_eval` trong môi trường dự án.
Mỗi câu trong `eval/questions.json` được đọc nguyên văn bằng Nam Minh.
Groq Whisper nhận dạng câu hỏi. Ứng dụng tra cứu bản nhận dạng, gửi kết quả
cho Groq nếu có rồi tạo tệp trả lời giọng Hoài My. Lệnh này không dùng mic.

Nhật ký có tiền tố `logs/transcript-cp5-`. Thư mục `logs/cp5-*` lưu tệp WAV
và kết quả từng câu. Khi một dịch vụ gặp lỗi, đợi lần chạy kết thúc và
chạy lại với `--retry-only` để tiếp tục các câu đã ghi nhận lỗi. Chạy lại
không có cờ để xử lý cả các câu chưa bắt đầu. Không chạy hai tiến trình
trên cùng một câu. Dữ liệu được dùng lại theo bộ câu hỏi, FAQ và cấu hình.
Để đo mới hoàn toàn, đổi tên thư mục và nhật ký phiên cũ trước khi chạy.

Xem [báo cáo CP5](docs/EVALUATION.md) và [thông tin nộp bài](report/README.md).
