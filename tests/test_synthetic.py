import io
import wave
from unittest.mock import AsyncMock, Mock

from voice_agent import synthetic
from voice_agent.config import load_config
from voice_agent.transcript import TranscriptLogger, read_transcript


async def test_turn_uses_heard_text(monkeypatch, tmp_path):
    monkeypatch.setattr(synthetic, "AUDIO", tmp_path)
    pcm = b"\x01\x00" * 480
    (tmp_path / "q1.wav").write_bytes(synthetic.wav_bytes(pcm))
    monkeypatch.setattr(synthetic, "transcribe", Mock(return_value="heard"))
    monkeypatch.setattr(synthetic, "search_knowledge", Mock(return_value={"found": True}))
    answer = Mock(return_value="reply")
    monkeypatch.setattr(synthetic, "answer", answer)
    monkeypatch.setattr(synthetic, "synthesize", AsyncMock(return_value=pcm))
    log = TranscriptLogger("test", tmp_path)
    assert await synthetic.turn(load_config({}), None, log, 1, "original")
    assert answer.call_args.args[2] == "heard"
    assert answer.call_args.kwargs["strict"]
    user, assistant, audio = read_transcript(log.path)
    assert user["text"] == "heard"
    assert assistant["text"] == "reply"
    assert audio["total_s"] >= 0
    with wave.open(io.BytesIO((tmp_path / audio["text"]).read_bytes())) as stream:
        assert stream.getnframes() == 480


async def test_missing_input_is_logged(tmp_path, monkeypatch):
    monkeypatch.setattr(synthetic, "AUDIO", tmp_path)
    log = TranscriptLogger("missing", tmp_path)
    assert not await synthetic.turn(None, None, log, 2, "question")
    assert read_transcript(log.path)[0]["stage"] == "input"
