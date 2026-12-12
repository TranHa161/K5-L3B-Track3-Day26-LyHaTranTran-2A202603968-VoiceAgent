from unittest.mock import Mock

import httpx

from voice_agent import edge_chat
from voice_agent.config import load_config


def test_edge_chat(monkeypatch):
    cfg = load_config(
        {
            "TTS_PROVIDER": "edge",
            "TTS_VOICE": "vi-VN-HoaiMyNeural",
            "LLM_BASE_URL": "https://api.groq.com/openai/v1",
            "OPENAI_API_KEY": "gsk_fake",
        }
    )
    cfg.validate()
    assert "edge" not in cfg.required_providers()
    cfg.summary()
    kb = edge_chat.KnowledgeBase.from_file(cfg.knowledge_path)
    post = Mock(
        return_value=httpx.Response(
            200,
            request=httpx.Request("POST", cfg.llm_base_url),
            json={"choices": [{"message": {"content": "Xin chào"}}]},
        )
    )
    monkeypatch.setattr(httpx, "post", post)
    monkeypatch.setattr(
        edge_chat,
        "search_knowledge",
        lambda *_: {"found": True, "query": "test", "results": [{"answer": "Dự phòng"}]},
    )
    assert edge_chat.answer(cfg, kb, "test") == "Xin chào"
    post.side_effect = httpx.ConnectError("offline")
    assert edge_chat.answer(cfg, kb, "test") == "Dự phòng"


def test_groq_ping_only_contacts_groq(monkeypatch):
    from voice_agent.cli import ping_provider

    get = Mock(return_value=httpx.Response(200))
    monkeypatch.setattr(httpx, "get", get)
    env = {"OPENAI_API_KEY": "gsk_fake"}
    assert not ping_provider(load_config(env), "openai")[0]
    get.assert_not_called()
    env["LLM_BASE_URL"] = "https://api.groq.com/openai/v1/"
    assert ping_provider(load_config(env), "openai")[0]
    assert get.call_args.args == ("https://api.groq.com/openai/v1/models",)


async def test_retry_before_playback(monkeypatch):
    from unittest.mock import AsyncMock

    from edge_tts.exceptions import NoAudioReceived

    render = AsyncMock(side_effect=[NoAudioReceived("offline"), b"pcm"])
    monkeypatch.setattr(edge_chat, "_render", render)
    monkeypatch.setattr(edge_chat.asyncio, "sleep", AsyncMock())
    assert await edge_chat.synthesize("test", "voice", 1, 24000) == b"pcm"
    assert render.await_count == 2


def test_groq_mic():
    from voice_agent.services import build_stt

    cfg = load_config({"OPENAI_API_KEY": "gsk_fake", "STT_MODEL": "whisper-large-v3-turbo"})
    assert type(build_stt(cfg)).__name__ == "GroqSTTService"
