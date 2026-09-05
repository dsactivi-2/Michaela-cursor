from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import StrEnum
from typing import Any
from zoneinfo import ZoneInfo

from .events import EventJournal


class Outcome(StrEnum):
    TERMIN = "termin"
    INTERESSIERT = "interessiert"
    ABGELEHNT = "abgelehnt"
    MAILBOX = "mailbox"
    KEINE_ANTWORT = "keine_antwort"


class AppointmentKind(StrEnum):
    HUMAN = "human"
    AI = "ai"


def _parse_aware_iso(value: str) -> datetime:
    normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise ValueError("invalid ISO appointment time") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("appointment time must be timezone-aware")
    return parsed


def appointment_end(start: str) -> str:
    parsed = _parse_aware_iso(start).astimezone(ZoneInfo("Europe/Berlin"))
    return (parsed + timedelta(minutes=30)).isoformat()


@dataclass(slots=True)
class CallState:
    """Canonical state and invariants for one outbound conversation."""

    metadata: dict[str, Any]
    identity: bool | None = None
    permission: bool | None = None
    energy_type: str | None = None
    outcome: Outcome | None = None
    appointment_kind: AppointmentKind | None = None
    booked_slot_id: str | None = None
    booked_start: str | None = None
    booked_end: str | None = None
    final_results: dict[str, Any] | None = None
    journal: EventJournal | None = None
    _offered_slots: dict[str, AppointmentKind] = field(default_factory=dict, repr=False)
    _values: dict[str, Any] = field(default_factory=dict, repr=False)

    def __post_init__(self) -> None:
        if self.journal is None:
            call_id = str(self.metadata.get("room") or "unbound-call")
            self.journal = EventJournal(call_id=call_id)

    def get(self, key: str, default: Any = None) -> Any:
        known = {
            "identitaet": self.identity,
            "permission": self.permission,
            "energieart": self.energy_type,
            "outcome": self.outcome.value if self.outcome else None,
            "termin_art": self.appointment_kind.value
            if self.appointment_kind
            else None,
            "termin_start": self.booked_start,
            "termin_ende": self.booked_end,
        }
        if key in known:
            value = known[key]
            return default if value is None else value
        return self._values.get(key, default)

    def __getitem__(self, key: str) -> Any:
        sentinel = object()
        value = self.get(key, sentinel)
        if value is sentinel:
            raise KeyError(key)
        return value

    def __setitem__(self, key: str, value: Any) -> None:
        if key == "identitaet":
            self.identity = value
        elif key == "permission":
            self.permission = value
        elif key == "energieart":
            self.energy_type = value
        elif key == "outcome":
            self.set_outcome(value)
        elif key == "termin_art":
            self.appointment_kind = AppointmentKind(value) if value else None
        elif key == "termin_start":
            self.booked_start = value
            self.booked_end = appointment_end(value) if value else None
        elif key == "termin_ende":
            expected = appointment_end(self.booked_start) if self.booked_start else None
            if value is not None and value != expected:
                raise ValueError("appointment end must equal start plus 30 minutes")
            self.booked_end = value
        else:
            self._values[key] = value

    def set_outcome(self, value: Outcome | str | None) -> None:
        if value is None:
            self.outcome = None
            return
        try:
            self.outcome = value if isinstance(value, Outcome) else Outcome(value)
        except ValueError as exc:
            raise ValueError(f"unsupported outcome: {value}") from exc

    def require_call_binding(self) -> tuple[str, str]:
        customer_id = str(self.metadata.get("kunden_id") or "").strip()
        room = str(self.metadata.get("room") or "").strip()
        if not customer_id or not room:
            raise ValueError("call binding requires kunden_id and room metadata")
        return customer_id, room

    def offer_slots(
        self,
        kind: AppointmentKind | str,
        slot_ids: list[str],
    ) -> None:
        appointment_kind = (
            kind if isinstance(kind, AppointmentKind) else AppointmentKind(kind)
        )
        for slot_id in slot_ids:
            prefix, separator, start = slot_id.partition("|")
            if not separator or prefix != appointment_kind.value:
                raise ValueError("offered slot does not match appointment kind")
            _parse_aware_iso(start)
            self._offered_slots[slot_id] = appointment_kind

    def confirm_booking(
        self,
        kind: AppointmentKind | str,
        slot_id: str,
        *,
        explicitly_confirmed: bool,
    ) -> None:
        appointment_kind = self.validate_booking(
            kind, slot_id, explicitly_confirmed=explicitly_confirmed
        )
        _, _, start = slot_id.partition("|")
        berlin_start = _parse_aware_iso(start).astimezone(ZoneInfo("Europe/Berlin"))
        self.appointment_kind = appointment_kind
        self.booked_slot_id = slot_id
        self.booked_start = berlin_start.isoformat()
        self.booked_end = appointment_end(self.booked_start)

    def validate_booking(
        self,
        kind: AppointmentKind | str,
        slot_id: str,
        *,
        explicitly_confirmed: bool,
    ) -> AppointmentKind:
        if not explicitly_confirmed:
            raise ValueError("booking requires explicit confirmation")
        appointment_kind = (
            kind if isinstance(kind, AppointmentKind) else AppointmentKind(kind)
        )
        offered_kind = self._offered_slots.get(slot_id)
        if offered_kind is None:
            raise ValueError("slot was not offered in this call")
        if offered_kind is not appointment_kind:
            raise ValueError("slot does not match appointment kind")
        return appointment_kind

    def as_public_flow(self) -> dict[str, Any]:
        public = {
            "identitaet": self.identity,
            "permission": self.permission,
            "energieart": self.energy_type,
            "outcome": self.outcome.value if self.outcome else None,
            "termin_art": self.appointment_kind.value
            if self.appointment_kind
            else None,
            "termin_start": self.booked_start,
            "termin_ende": self.booked_end,
        }
        allowed_extra = {
            "abbruch",
            "ident_grund",
            "jahresverbrauch",
            "jetzt",
        }
        public.update(
            {key: value for key, value in self._values.items() if key in allowed_extra}
        )
        return {key: value for key, value in public.items() if value is not None}

    def validate_final(self) -> None:
        if self.outcome is None:
            raise ValueError("final result requires an explicit outcome")
        expected_kind = {
            Outcome.TERMIN: AppointmentKind.HUMAN,
            Outcome.INTERESSIERT: AppointmentKind.AI,
        }.get(self.outcome)
        has_booking = all((self.booked_slot_id, self.booked_start, self.booked_end))
        if expected_kind is not None:
            if self.appointment_kind is not expected_kind or not has_booking:
                raise ValueError(
                    f"{self.outcome.value} requires a confirmed {expected_kind.value} booking"
                )
            return
        if self.appointment_kind is not None or has_booking:
            raise ValueError("non-appointment outcomes cannot contain a booking")
