from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Protocol
from urllib.parse import urlparse

import aiohttp

from .state import AppointmentKind, Outcome

_SLOT_PATTERN = re.compile(
    r"(?P<kind>human|ai)\|(?P<start>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:\d{2}))"
)


class BackendError(RuntimeError):
    """Safe failure raised by an Energy backend adapter."""


@dataclass(frozen=True, slots=True)
class BackendConfig:
    base_url: str
    webhook_key: str = field(repr=False)
    timeout_seconds: float = 7.0

    def __post_init__(self) -> None:
        base_url = self.base_url.rstrip("/")
        parsed = urlparse(base_url)
        local_hosts = {"127.0.0.1", "localhost", "::1"}
        if parsed.scheme != "https" and parsed.hostname not in local_hosts:
            raise ValueError("remote Energy backend URLs must use HTTPS")
        if self.timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")
        object.__setattr__(self, "base_url", base_url)

    def endpoint(self, path: str) -> str:
        return f"{self.base_url}/{path.lstrip('/')}"


class EnergyBackend(Protocol):
    async def get_customer(self, customer_id: str, room: str) -> str: ...

    async def get_slots(
        self,
        customer_id: str,
        room: str,
        kind: AppointmentKind | str,
        *,
        start: str | None = None,
        days: str | None = None,
    ) -> str: ...

    async def book_slot(
        self,
        customer_id: str,
        room: str,
        kind: AppointmentKind | str,
        slot_id: str,
        *,
        idempotency_key: str,
    ) -> str: ...

    async def save_result(
        self,
        payload: dict[str, Any],
        *,
        idempotency_key: str,
    ) -> str: ...


class N8nEnergyBackend:
    """Single production seam for all Energy webhook operations."""

    def __init__(
        self,
        config: BackendConfig,
        session_factory: Callable[[], aiohttp.ClientSession],
    ) -> None:
        self._config = config
        self._session_factory = session_factory

    def _headers(self, idempotency_key: str | None = None) -> dict[str, str]:
        if not self._config.webhook_key:
            raise BackendError("ENERGY_WEBHOOK_KEY is required")
        headers = {"X-Energy-Key": self._config.webhook_key}
        if idempotency_key:
            headers["X-Idempotency-Key"] = idempotency_key
        return headers

    async def _post(
        self,
        path: str,
        payload: dict[str, Any],
        *,
        idempotency_key: str | None = None,
    ) -> str:
        timeout = aiohttp.ClientTimeout(total=self._config.timeout_seconds)
        try:
            async with self._session_factory().post(
                self._config.endpoint(path),
                timeout=timeout,
                headers=self._headers(idempotency_key),
                json=payload,
            ) as response:
                body = await response.text()
                if response.status >= 400:
                    raise BackendError(
                        f"Energy backend returned HTTP {response.status}"
                    )
                return body
        except BackendError:
            raise
        except (TimeoutError, aiohttp.ClientError) as exc:
            raise BackendError("Energy backend request failed") from exc

    async def get_customer(self, customer_id: str, room: str) -> str:
        return await self._post(
            "energy-get-kunde", {"kunden_id": customer_id, "room": room}
        )

    async def get_slots(
        self,
        customer_id: str,
        room: str,
        kind: AppointmentKind | str,
        *,
        start: str | None = None,
        days: str | None = None,
    ) -> str:
        normalized_kind = validate_appointment_kind(
            kind.value if isinstance(kind, AppointmentKind) else kind
        )
        payload = {
            key: value
            for key, value in {
                "kunden_id": customer_id,
                "room": room,
                "termin_art": normalized_kind,
                "von": start,
                "tage": days,
            }.items()
            if value is not None
        }
        return await self._post("get-termine", payload)

    async def book_slot(
        self,
        customer_id: str,
        room: str,
        kind: AppointmentKind | str,
        slot_id: str,
        *,
        idempotency_key: str,
    ) -> str:
        normalized_kind = validate_appointment_kind(
            kind.value if isinstance(kind, AppointmentKind) else kind
        )
        return await self._post(
            "book-termin",
            {
                "kunden_id": customer_id,
                "room": room,
                "termin_art": normalized_kind,
                "slot_id": slot_id,
            },
            idempotency_key=idempotency_key,
        )

    async def save_result(
        self,
        payload: dict[str, Any],
        *,
        idempotency_key: str,
    ) -> str:
        return await self._post(
            "energy-call-result", payload, idempotency_key=idempotency_key
        )


class FakeEnergyBackend:
    """Deterministic backend for unit and conversation-flow tests."""

    def __init__(self) -> None:
        self.customer_response = "{}"
        self.slots_response = '{"slots":[]}'
        self.booking_response = '{"booked":true}'
        self.result_response = '{"saved":true}'
        self.calls: list[dict[str, Any]] = []

    async def get_customer(self, customer_id: str, room: str) -> str:
        self.calls.append(
            {"operation": "get_customer", "customer_id": customer_id, "room": room}
        )
        return self.customer_response

    async def get_slots(
        self,
        customer_id: str,
        room: str,
        kind: AppointmentKind | str,
        *,
        start: str | None = None,
        days: str | None = None,
    ) -> str:
        normalized_kind = validate_appointment_kind(
            kind.value if isinstance(kind, AppointmentKind) else kind
        )
        self.calls.append(
            {
                "operation": "get_slots",
                "customer_id": customer_id,
                "room": room,
                "kind": normalized_kind,
                "start": start,
                "days": days,
            }
        )
        return self.slots_response

    async def book_slot(
        self,
        customer_id: str,
        room: str,
        kind: AppointmentKind | str,
        slot_id: str,
        *,
        idempotency_key: str,
    ) -> str:
        normalized_kind = validate_appointment_kind(
            kind.value if isinstance(kind, AppointmentKind) else kind
        )
        self.calls.append(
            {
                "operation": "book_slot",
                "customer_id": customer_id,
                "room": room,
                "kind": normalized_kind,
                "slot_id": slot_id,
                "idempotency_key": idempotency_key,
            }
        )
        return self.booking_response

    async def save_result(
        self,
        payload: dict[str, Any],
        *,
        idempotency_key: str,
    ) -> str:
        self.calls.append(
            {
                "operation": "save_result",
                "payload": json.loads(json.dumps(payload)),
                "idempotency_key": idempotency_key,
            }
        )
        return self.result_response


def validate_outcome(value: str) -> str:
    try:
        return Outcome(value).value
    except ValueError as exc:
        raise ValueError(f"unsupported outcome: {value}") from exc


def validate_appointment_kind(value: str) -> str:
    try:
        return AppointmentKind(value).value
    except ValueError as exc:
        raise ValueError(f"unsupported appointment kind: {value}") from exc


def build_idempotency_key(job_id: str, room: str, operation: str) -> str:
    if not job_id or not room or not operation:
        raise ValueError("job_id, room, and operation are required")
    raw = f"{job_id}\x1f{room}\x1f{operation}".encode()
    return hashlib.sha256(raw).hexdigest()


def extract_slot_ids(payload: str, kind: AppointmentKind | str) -> list[str]:
    appointment_kind = validate_appointment_kind(
        kind.value if isinstance(kind, AppointmentKind) else kind
    )
    slots: list[str] = []
    for match in _SLOT_PATTERN.finditer(payload):
        if match.group("kind") != appointment_kind:
            continue
        slot_id = match.group(0)
        if slot_id not in slots:
            slots.append(slot_id)
    return slots
