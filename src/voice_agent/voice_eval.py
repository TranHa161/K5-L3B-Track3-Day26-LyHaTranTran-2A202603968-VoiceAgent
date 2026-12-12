"""Run the complete evaluation on synthetic Vietnamese speech. Resume failed stages."""

import argparse
import asyncio
import hashlib
import json
from time import perf_counter

from .config import PROJECT_ROOT, load_config
from .edge_chat import answer, synthesize
from .evaluation import load_cases
from .knowledge import KnowledgeBase
from .synthetic import transcribe, wav_bytes
from .tools import search_knowledge
from .transcript import LOG_DIR, TranscriptLogger


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retry-only", action="store_true", help="Retry recorded failures only")
    args = parser.parse_args()
    cfg = load_config()
    key = cfg.api_key("openai")
    if not key.startswith("gsk_") or cfg.tts_provider != "edge":
        raise ValueError("Requires Groq and Edge")
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    source = PROJECT_ROOT / "eval/questions.json"
    cases = load_cases(source)
    signature = (
        cfg.kb_min_score,
        cfg.kb_top_k,
        cfg.model_for("llm"),
        cfg.llm_temperature,
        cfg.llm_max_tokens,
        cfg.tts_voice,
        cfg.tts_speed,
    )
    digest = hashlib.sha256(
        source.read_bytes() + cfg.knowledge_path.read_bytes() + repr(signature).encode()
    ).hexdigest()[:12]
    log = TranscriptLogger(f"cp5-{digest}")
    folder = LOG_DIR / log.session_id
    folder.mkdir(exist_ok=True)
    print(folder.name, flush=True)
    limit = asyncio.Semaphore(5)

    async def run(i, case):
        async with limit:
            record = folder / f"{i}.json"
            row = json.loads(record.read_text(encoding="utf8")) if record.exists() else {}
            path = folder / f"q{i}.wav"
            out = folder / f"a{i}.wav"
            if out.exists() and row.get("complete"):
                return True
            stage = "input"
            try:
                if not path.exists():
                    pcm = await synthesize(case.question, "vi-VN-NamMinhNeural", 1, 24000)
                    path.write_bytes(wav_bytes(pcm))
                data = path.read_bytes()
                start = perf_counter()
                if "heard" not in row:
                    stage = "stt"
                    row["heard"] = await asyncio.to_thread(transcribe, key, data)
                    log.write("user", row["heard"], case=i, synthetic=True)
                if "reply" not in row:
                    stage = "answer"
                    hits = search_knowledge(kb, cfg, row["heard"])
                    row["got"] = hits["results"][0]["question"] if hits["found"] else None
                    row["reply"] = await asyncio.to_thread(
                        answer, cfg, kb, row["heard"], strict=True
                    )
                    log.write("assistant", row["reply"], case=i)
                stage = "tts"

                def mark():
                    if not row.get("resumed"):
                        row.setdefault("ttfb", round(perf_counter() - start, 3))

                pcm = await synthesize(
                    row["reply"], cfg.tts_voice, cfg.tts_speed, 24000, on_audio=mark
                )
                out.write_bytes(wav_bytes(pcm))
                row["complete"] = True
                log.write("audio", out.name, case=i, ttfb=row.get("ttfb"))
            except Exception as exc:
                row.setdefault("errors", []).append([stage, type(exc).__name__])
                if "heard" in row:
                    row["resumed"] = True
                print(i, stage, type(exc).__name__, flush=True)
            record.write_text(json.dumps(row, ensure_ascii=False), encoding="utf8")
            print(i, row.get("complete", False), flush=True)
            return row.get("complete", False)

    selected = [
        (i, c)
        for i, c in enumerate(cases, 1)
        if not args.retry_only or (folder / f"{i}.json").exists()
    ]
    done = await asyncio.gather(*(run(i, c) for i, c in selected))
    print(sum(done), len(done))
    return int(not all(done))


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
