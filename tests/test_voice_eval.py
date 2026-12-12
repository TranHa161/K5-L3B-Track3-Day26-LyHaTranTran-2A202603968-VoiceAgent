import json
from unittest.mock import AsyncMock

from voice_agent import voice_eval
from voice_agent.config import load_config
from voice_agent.evaluation import EvalCase
from voice_agent.transcript import TranscriptLogger, read_transcript


async def test_voice_eval_resumes_only_missing_audio(tmp_path, monkeypatch):
    import sys

    cfg = load_config({"OPENAI_API_KEY": "gsk_fake", "TTS_PROVIDER": "edge"})
    monkeypatch.setattr(sys, "argv", ["voice_eval"])
    monkeypatch.setattr(voice_eval, "load_config", lambda: cfg)
    monkeypatch.setattr(voice_eval, "LOG_DIR", tmp_path)
    monkeypatch.setattr(voice_eval, "TranscriptLogger", lambda sid: TranscriptLogger(sid, tmp_path))
    monkeypatch.setattr(voice_eval, "load_cases", lambda _: [EvalCase("test", None)])
    monkeypatch.setattr(voice_eval, "transcribe", lambda *_: "xyzzy")
    speech = AsyncMock(side_effect=[bytes(80), TimeoutError(), bytes(90)])
    monkeypatch.setattr(voice_eval, "synthesize", speech)
    assert await voice_eval.main() == 1
    monkeypatch.setattr(sys, "argv", ["voice_eval", "--retry-only"])
    assert await voice_eval.main() == 0
    assert await voice_eval.main() == 0
    assert speech.await_count == 3
    rows = read_transcript(next(tmp_path.glob("*.jsonl")))
    assert [row["role"] for row in rows] == ["user", "assistant", "audio"]
    result = json.loads(next(tmp_path.glob("*/1.json")).read_text(encoding="utf8"))
    assert result["complete"] and "ttfb" not in result
