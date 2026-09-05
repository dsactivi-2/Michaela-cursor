from pathlib import Path

import pytest

from michaela.config import AgentSettings


def test_settings_read_only_explicit_environment(monkeypatch) -> None:
    monkeypatch.setenv("ENERGY_WEBHOOK_BASE_URL", "http://localhost:5678/webhook")
    monkeypatch.setenv("ENERGY_WEBHOOK_KEY", "secret")
    monkeypatch.setenv("MICHAELA_EVENT_LOG_PATH", "/tmp/michaela-events.jsonl")
    monkeypatch.setenv("MICHAELA_LLM_FALLBACK_MODELS", "model/a, model/b")
    monkeypatch.setenv("MICHAELA_STT_FALLBACK_MODELS", "stt/a")
    monkeypatch.setenv("MICHAELA_TTS_FALLBACK_MODELS", "tts/a,tts/b")
    monkeypatch.setenv("MICHAELA_PREEMPTIVE_GENERATION", "true")

    settings = AgentSettings.from_env()

    assert settings.backend.base_url == "http://localhost:5678/webhook"
    assert settings.backend.webhook_key == "secret"
    assert settings.event_log_path == Path("/tmp/michaela-events.jsonl")
    assert settings.llm_fallback_models == ("model/a", "model/b")
    assert settings.stt_fallback_models == ("stt/a",)
    assert settings.tts_fallback_models == ("tts/a", "tts/b")
    assert settings.preemptive_generation is True


def test_settings_reject_invalid_boolean(monkeypatch) -> None:
    monkeypatch.setenv("MICHAELA_EXPRESSIVE", "sometimes")

    with pytest.raises(ValueError, match="MICHAELA_EXPRESSIVE"):
        AgentSettings.from_env()
