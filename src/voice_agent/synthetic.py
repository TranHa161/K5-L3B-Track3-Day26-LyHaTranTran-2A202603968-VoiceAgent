"""CP1 test with synthesized speech only. No microphone access."""

import asyncio
import io
import time
import wave
from uuid import uuid4

import httpx

from .config import PROJECT_ROOT, load_config
from .edge_chat import answer, synthesize
from .knowledge import KnowledgeBase
from .tools import search_knowledge
from .transcript import LOG_DIR, TranscriptLogger

QUESTIONS = (
    "Voice agent là gì?",
    "VAD phát hiện giọng nói là gì?",
    "Làm sao để giảm độ trễ?",
    "Barge-in hay ngắt lời là gì?",
    "Hôm nay giá vàng bao nhiêu?",
)
AUDIO = LOG_DIR / "cp1-synthetic"


def wav_bytes(pcm):
    if not pcm:
        raise ValueError("Empty speech")
    buf = io.BytesIO()
    with wave.open(buf, "wb") as stream:
        stream.setparams((1, 2, 24000, 0, "NONE", ""))
        stream.writeframes(pcm)
    return buf.getvalue()


async def prepare(i, text):
    AUDIO.mkdir(exist_ok=True, parents=True)
    path = AUDIO / f"q{i}.wav"
    if path.exists():
        return
    start = time.perf_counter()
    try:
        data = await synthesize(text, "vi-VN-NamMinhNeural", 1, 24000)
        path.write_bytes(wav_bytes(data))
        print(i, len(data), round(time.perf_counter() - start, 2), flush=True)
    except Exception as exc:
        print(i, type(exc).__name__, flush=True)


async def prepare_all():
    await asyncio.gather(*(prepare(i, q) for i, q in enumerate(QUESTIONS, 1)))


def transcribe(key, data):
    response = httpx.post(
        "https://api.groq.com/openai/v1/audio/transcriptions",
        headers={"Authorization": "Bearer " + key},
        data={
            "model": "whisper-large-v3-turbo",
            "language": "vi",
        },
        files={"file": ("question.wav", data, "audio/wav")},
        timeout=30,
    )
    response.raise_for_status()
    text = response.json()["text"].strip()
    if not text:
        raise ValueError("Empty transcript")
    return text


async def turn(cfg, kb, log, i, question):
    stage = "input"
    metrics = {"case": i}
    try:
        data = (AUDIO / f"q{i}.wav").read_bytes()
        stage = "stt"
        start = time.perf_counter()
        heard = await asyncio.to_thread(transcribe, cfg.api_key("openai"), data)
        stt = time.perf_counter()
        metrics["stt_s"] = round(stt - start, 3)
        log.write("user", heard, synthetic_input=question, **metrics)
        stage = "answer"
        hits = search_knowledge(kb, cfg, heard)
        metrics["source"] = "Groq" if hits["found"] else "local"
        reply = await asyncio.to_thread(answer, cfg, kb, heard, strict=True)
        ready = time.perf_counter()
        metrics["answer_s"] = round(ready - stt, 3)
        log.write("assistant", reply, **metrics)
        print(i, heard, reply, flush=True)
        stage = "tts"
        pcm = await synthesize(reply, cfg.tts_voice, cfg.tts_speed, 24000)
        end = time.perf_counter()
        metrics["tts_s"] = round(end - ready, 3)
        metrics["total_s"] = round(end - start, 3)
        path = AUDIO / f"{log.session_id}-{i}.wav"
        path.write_bytes(wav_bytes(pcm))
        log.write("audio", path.name, **metrics)
        print("OK", metrics, flush=True)
        return True
    except Exception as exc:
        reason = type(exc).__name__
        if isinstance(exc, httpx.HTTPStatusError):
            reason += str(exc.response.status_code)
        log.write("error", reason, stage=stage, **metrics)
        print(i, stage, reason, flush=True)
        return False


async def main():
    cfg = load_config()
    if not cfg.api_key("openai").startswith("gsk_") or cfg.tts_provider != "edge":
        raise ValueError("Requires Groq key and Edge TTS")
    kb = KnowledgeBase.from_file(PROJECT_ROOT / "knowledge" / "cp1.md")
    log = TranscriptLogger("synthetic-" + uuid4().hex)
    print(log.path.name, flush=True)
    await prepare_all()
    results = await asyncio.gather(*(turn(cfg, kb, log, i, q) for i, q in enumerate(QUESTIONS, 1)))
    print(sum(results), "/", len(results))
    return int(not all(results))


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
