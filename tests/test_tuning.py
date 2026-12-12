from unittest.mock import Mock

from voice_agent import tuning
from voice_agent.config import load_config


async def test_ttfb_waits_for_nonempty_audio(monkeypatch):
    async def stream():
        yield {"type": "WordBoundary"}
        yield {"type": "audio", "data": b""}
        yield {"type": "audio", "data": b"mp3"}
        raise AssertionError("Read beyond first audio")

    service = Mock()
    service.stream = stream
    monkeypatch.setattr(tuning.edge_tts, "Communicate", Mock(return_value=service))
    monkeypatch.setattr(tuning, "perf_counter", lambda: 42.5)
    assert await tuning.first_audio("test", load_config({})) == 42.5


async def test_offline_runs_all_thresholds_without_audio(monkeypatch, capsys):
    import sys

    monkeypatch.setattr(sys, "argv", ["tuning", "--offline"])
    monkeypatch.setattr(tuning, "load_config", lambda: load_config({}))
    monkeypatch.setattr(tuning, "inputs", Mock(side_effect=AssertionError("network")))
    assert await tuning.main() == 0
    lines = capsys.readouterr().out.splitlines()
    assert [line.split()[0] for line in lines] == [f"{t:.2f}" for t in tuning.THRESHOLDS]
