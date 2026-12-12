"""Keyboard Q&A and Edge speech playback on Windows."""

import asyncio
import io
import json
import wave
from uuid import uuid4

import httpx

from .config import load_config
from .knowledge import KnowledgeBase
from .tools import search_knowledge
from .transcript import TranscriptLogger


async def synthesize(text, voice, speed, sample_rate, *, on_audio=None):
    from edge_tts.exceptions import IncompleteAudio, NoAudioReceived, WebSocketError

    for attempt in range(3):
        try:
            return await asyncio.wait_for(_render(text, voice, speed, sample_rate, on_audio), 15)
        except (TimeoutError, NoAudioReceived, IncompleteAudio, WebSocketError):
            if attempt == 2:
                raise
            await asyncio.sleep(attempt + 1)


async def _render(text, voice, speed, sample_rate, on_audio):
    import av
    import edge_tts

    speech = edge_tts.Communicate(text, voice, rate=f"{round((speed - 1) * 100):+d}%")
    mp3 = io.BytesIO()
    async for chunk in speech.stream():
        if chunk["type"] == "audio":
            if not mp3.tell() and on_audio and chunk["data"]:
                on_audio()
            mp3.write(chunk["data"])
    mp3.seek(0)
    converter = av.AudioResampler(format="s16", layout="mono", rate=sample_rate)
    with av.open(mp3, format="mp3") as audio:
        frames = [out for frame in audio.decode(audio=0) for out in converter.resample(frame)]
        frames.extend(converter.resample(None))
        return b"".join(frame.to_ndarray().tobytes() for frame in frames)


def speak(cfg, text):
    import winsound

    pcm = asyncio.run(synthesize(text, cfg.tts_voice, cfg.tts_speed, 24000))
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as audio:
        audio.setparams((1, 2, 24000, 0, "NONE", ""))
        audio.writeframes(pcm)
    winsound.PlaySound(buffer.getvalue(), winsound.SND_MEMORY)


def answer(cfg, kb, question, *, strict=False):
    hits = search_knowledge(kb, cfg, question)
    if not hits["found"]:
        return "Mình chưa có thông tin về câu hỏi này trong tài liệu."
    fallback = hits["results"][0]["answer"]
    if not cfg.api_key("openai").startswith("gsk_"):
        if strict:
            raise ValueError("Missing Groq key")
        print("Thiếu key Groq. Đang đọc kết quả tra cứu.")
        return fallback
    payload = {
        "model": cfg.model_for("llm"),
        "messages": [
            {
                "role": "system",
                "content": "Trả lời ngắn gọn bằng tiếng Việt, chỉ dựa vào "
                "tài liệu được cung cấp. Nếu thiếu dữ liệu, hãy nói rõ. "
                "Dùng tối đa hai câu văn nói, không Markdown, không liệt kê.",
            },
            {"role": "user", "content": json.dumps(hits, ensure_ascii=False)},
        ],
        "max_completion_tokens": cfg.llm_max_tokens,
        "temperature": cfg.llm_temperature,
    }
    if not strict and cfg.persona:
        payload["messages"][0]["content"] += " " + cfg.persona
    if strict:
        payload["messages"][0]["content"] += " Chỉ dùng một câu tối đa 22 từ."
    if payload["model"].startswith("openai/gpt-oss"):
        payload["reasoning_effort"] = "low"
    try:
        response = httpx.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": "Bearer " + cfg.api_key("openai")},
            json=payload,
            timeout=25,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        if content and content.strip():
            return content.strip()
    except (httpx.HTTPError, ValueError, KeyError, TypeError, IndexError) as exc:
        if strict:
            raise
        print(f"Lỗi Groq ({type(exc).__name__}).")
    if strict:
        raise ValueError("Empty Groq response")
    print("Đang đọc kết quả tra cứu trực tiếp.")
    return fallback


def cmd_chat(args):
    cfg = load_config()
    if (
        cfg.tts_provider != "edge"
        or cfg.llm_base_url.rstrip("/") != "https://api.groq.com/openai/v1"
    ):
        print("Cần TTS_PROVIDER=edge và LLM_BASE_URL=https://api.groq.com/openai/v1")
        return 1
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    log = TranscriptLogger("chat-" + uuid4().hex)
    if cfg.greeting:
        print(cfg.greeting)
    print("Gõ câu hỏi hoặc /exit để thoát. Hội thoại được lưu trong logs/.")
    while True:
        try:
            question = input("Bạn > ").strip()
            if question.lower() == "/exit":
                return 0
            if not question:
                continue
            log.write("user", question)
            reply = answer(cfg, kb, question)
            print(f"{cfg.agent_name} > {reply}")
            log.write("assistant", reply)
            try:
                speak(cfg, reply)
            except Exception as exc:
                print(f"Không phát được Edge TTS ({type(exc).__name__}). Bạn vẫn có thể gõ tiếp.")
        except (EOFError, KeyboardInterrupt):
            return 0
