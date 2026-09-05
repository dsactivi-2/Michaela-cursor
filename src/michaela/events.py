from __future__ import annotations

import json
import logging
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

logger = logging.getLogger("agent-Michaela")

_REDACTED = "[redacted]"
_SENSITIVE_FIELDS = frozenset(
    {
        "antwort",
        "content",
        "grund",
        "kunde",
        "kunden_id",
        "message",
        "metadata",
        "nummer",
        "room",
        "satz",
        "telefonnummer",
        "transcript",
        "zeitraum",
        "quelle",
    }
)


@dataclass(slots=True)
class EventJournal:
    """Call-scoped structured events with PII-safe persistence."""

    call_id: str
    log_path: Path | None = None
    max_events: int = 40
    _events: deque[dict[str, Any]] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        if self.max_events < 1:
            raise ValueError("max_events must be positive")
        self._events = deque(maxlen=self.max_events)

    def record(
        self,
        event: str,
        *,
        error_class: str | None = None,
        **fields: Any,
    ) -> dict[str, Any]:
        row: dict[str, Any] = {
            "ts": datetime.now(ZoneInfo("Europe/Berlin")).isoformat(),
            "call_id": self.call_id,
            "evt": event,
            "error_class": error_class,
        }
        row.update(
            {
                key: self._safe_value(key, value)
                for key, value in fields.items()
                if value is not None
            }
        )
        self._events.append(row)
        logger.info("michaela_evt %s", json.dumps(row, ensure_ascii=False))
        self._persist(row)
        return dict(row)

    def snapshot(self) -> dict[str, Any]:
        events = [dict(event) for event in self._events]
        last = events[-1] if events else {}
        return {
            "events": events,
            "error_class": last.get("error_class"),
            "last_evt": last.get("evt"),
        }

    @staticmethod
    def _safe_value(key: str, value: Any) -> Any:
        if key.lower() in _SENSITIVE_FIELDS:
            return _REDACTED
        if isinstance(value, (str, int, float, bool)) or value is None:
            return value
        if isinstance(value, (list, tuple)):
            return [EventJournal._safe_value(key, item) for item in value]
        if isinstance(value, dict):
            return {
                nested_key: EventJournal._safe_value(nested_key, nested_value)
                for nested_key, nested_value in value.items()
            }
        return repr(value)

    def _persist(self, row: dict[str, Any]) -> None:
        if self.log_path is None:
            return
        try:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.log_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        except OSError as exc:
            logger.warning("event journal write failed: %s", exc)
