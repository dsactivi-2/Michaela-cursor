from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from .backend import BackendConfig


def _bool_env(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    normalized = raw.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"{name} must be a boolean")


@dataclass(frozen=True, slots=True)
class AgentSettings:
    backend: BackendConfig
    stt_model: str = "deepgram/nova-3"
    llm_model: str = "openai/gpt-4.1-mini"
    tts_model: str = "fishaudio/s2.1-pro"
    tts_voice: str = "beb3881240a84e5bb5ffb243b1c5d867"
    language: str = "de"
    expressive: bool = True
    preemptive_generation: bool = False
    simulation_mode: bool = False
    event_log_path: Path | None = None
    stt_fallback_models: tuple[str, ...] = field(default_factory=tuple)
    llm_fallback_models: tuple[str, ...] = field(default_factory=tuple)
    tts_fallback_models: tuple[str, ...] = field(default_factory=tuple)

    @classmethod
    def from_env(cls) -> AgentSettings:
        raw_log_path = os.environ.get("MICHAELA_EVENT_LOG_PATH", "").strip()

        def model_list(name: str) -> tuple[str, ...]:
            return tuple(
                model.strip()
                for model in os.environ.get(name, "").split(",")
                if model.strip()
            )

        llm_fallbacks = tuple(
            model.strip()
            for model in os.environ.get("MICHAELA_LLM_FALLBACK_MODELS", "").split(",")
            if model.strip()
        )
        return cls(
            backend=BackendConfig(
                base_url=os.environ.get(
                    "ENERGY_WEBHOOK_BASE_URL", "https://n8n-lk.activi.io/webhook"
                ),
                webhook_key=os.environ.get("ENERGY_WEBHOOK_KEY", "").strip(),
                timeout_seconds=float(
                    os.environ.get("ENERGY_WEBHOOK_TIMEOUT_SECONDS", "10")
                ),
            ),
            stt_model=os.environ.get("MICHAELA_STT_MODEL", "deepgram/nova-3"),
            llm_model=os.environ.get("MICHAELA_LLM_MODEL", "openai/gpt-4.1-mini"),
            tts_model=os.environ.get("MICHAELA_TTS_MODEL", "fishaudio/s2.1-pro"),
            tts_voice=os.environ.get(
                "MICHAELA_TTS_VOICE", "beb3881240a84e5bb5ffb243b1c5d867"
            ),
            language=os.environ.get("MICHAELA_LANGUAGE", "de"),
            expressive=_bool_env("MICHAELA_EXPRESSIVE", True),
            preemptive_generation=_bool_env("MICHAELA_PREEMPTIVE_GENERATION", False),
            simulation_mode=_bool_env("MICHAELA_SIMULATION_MODE", False),
            event_log_path=Path(raw_log_path).expanduser() if raw_log_path else None,
            stt_fallback_models=model_list("MICHAELA_STT_FALLBACK_MODELS"),
            llm_fallback_models=llm_fallbacks,
            tts_fallback_models=model_list("MICHAELA_TTS_FALLBACK_MODELS"),
        )
