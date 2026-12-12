"""CP4: compare retrieval thresholds with identical synthetic WAV inputs."""

import argparse
import asyncio
import json
from dataclasses import replace
from time import perf_counter
from uuid import uuid4

import edge_tts

from .config import PROJECT_ROOT, load_config
from .edge_chat import answer, synthesize
from .evaluation import load_cases, run_eval
from .knowledge import KnowledgeBase
from .synthetic import transcribe, wav_bytes
from .transcript import LOG_DIR

ROOT = LOG_DIR / "cp4"
QUESTIONS = (
    "Hạn nộp bài lúc mấy giờ?",
    "Nhóm được mấy người?",
    "Video dài mấy phút?",
    "Làm sao để mua thêm dung lượng Google Drive?",
    "Hôm nay thời tiết Hà Nội thế nào?",
)


async def prepare(i, question):
    ROOT.mkdir(exist_ok=True, parents=True)
    path = ROOT / f"q{i}.wav"
    if not path.exists():
        pcm = await synthesize(question, "vi-VN-NamMinhNeural", 1, 24000)
        path.write_bytes(wav_bytes(pcm))
    return path.read_bytes()


async def inputs():
    return await asyncio.gather(*(prepare(i, q) for i, q in enumerate(QUESTIONS, 1)))


THRESHOLDS = (0.20, 0.24, 0.40)


async def first_audio(reply, cfg):
    from contextlib import aclosing

    rate = f"{round((cfg.tts_speed - 1) * 100):+d}%"
    stream = edge_tts.Communicate(reply, cfg.tts_voice, rate=rate).stream()
    async with aclosing(stream):
        async for chunk in stream:
            if chunk["type"] == "audio" and chunk["data"]:
                return perf_counter()
    raise RuntimeError("no audio")


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="Only evaluate retrieval")
    args = parser.parse_args()
    base = load_config()
    kb = KnowledgeBase.from_file(base.knowledge_path)
    cases = load_cases(PROJECT_ROOT / "eval/questions.json")
    for t in THRESHOLDS:
        results = run_eval(kb, replace(base, kb_min_score=t), cases)
        misses = [i for i, r in enumerate(results, 1) if not r.passed]
        print(f"{t:.2f} {len(results)-len(misses)}/{len(results)} misses={misses}")
    if args.offline:
        return 0
    if not base.api_key("openai").startswith("gsk_") or base.tts_provider != "edge":
        raise ValueError("Requires Groq and Edge")
    data = await inputs()
    path = ROOT / f"run-{uuid4().hex}.jsonl"
    print(path.name, flush=True)
    failed = 0
    for i, wav in enumerate(data):
        offset = i % len(THRESHOLDS)
        for t in THRESHOLDS[offset:] + THRESHOLDS[:offset]:
            cfg = replace(base, kb_min_score=t)
            row = {"case": i + 1, "threshold": t}
            start = perf_counter()
            try:
                heard = transcribe(cfg.api_key("openai"), wav)
                row["heard"] = heard
                reply = answer(cfg, kb, heard, strict=True)
                row["reply"] = reply
                for attempt in range(3):
                    row["attempts"] = attempt + 1
                    try:
                        end = await asyncio.wait_for(first_audio(reply, cfg), timeout=15)
                        row["ttfb_s"] = round(end - start, 3)
                        break
                    except Exception:
                        if attempt == 2:
                            raise
                        await asyncio.sleep(attempt + 1)
            except Exception as exc:
                row["error"] = type(exc).__name__
                failed += 1
            with path.open("a", encoding="utf8") as log:
                print(json.dumps(row, ensure_ascii=False), file=log)
            print(row, flush=True)
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
