from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from michaela.state import (
    AppointmentKind,
    CallState,
    Outcome,
    appointment_end,
)


def test_outcome_rejects_unknown_values() -> None:
    state = CallState(metadata={})

    with pytest.raises(ValueError, match="unsupported outcome"):
        state.set_outcome("maybe")


def test_booking_requires_an_offered_slot_and_explicit_confirmation() -> None:
    state = CallState(metadata={"kunden_id": "K-1", "room": "room-1"})
    state.offer_slots(AppointmentKind.AI, ["ai|2026-09-24T15:00:00+02:00"])

    with pytest.raises(ValueError, match="explicit confirmation"):
        state.confirm_booking(
            AppointmentKind.AI,
            "ai|2026-09-24T15:00:00+02:00",
            explicitly_confirmed=False,
        )

    with pytest.raises(ValueError, match="not offered"):
        state.confirm_booking(
            AppointmentKind.AI,
            "ai|2026-09-24T16:00:00+02:00",
            explicitly_confirmed=True,
        )


def test_booking_rejects_a_slot_for_the_wrong_appointment_kind() -> None:
    state = CallState(metadata={"kunden_id": "K-1", "room": "room-1"})
    state.offer_slots(AppointmentKind.HUMAN, ["human|2026-09-24T15:00:00+02:00"])

    with pytest.raises(ValueError, match="does not match"):
        state.confirm_booking(
            AppointmentKind.AI,
            "human|2026-09-24T15:00:00+02:00",
            explicitly_confirmed=True,
        )


def test_successful_booking_produces_canonical_start_and_end() -> None:
    state = CallState(metadata={"kunden_id": "K-1", "room": "room-1"})
    slot = "ai|2026-09-24T15:00:00+02:00"
    state.offer_slots(AppointmentKind.AI, [slot])

    state.confirm_booking(AppointmentKind.AI, slot, explicitly_confirmed=True)

    assert state.booked_start == "2026-09-24T15:00:00+02:00"
    assert state.booked_end == "2026-09-24T15:30:00+02:00"


def test_booking_validation_does_not_mutate_state() -> None:
    state = CallState(metadata={"kunden_id": "K-1", "room": "room-1"})
    slot = "ai|2026-09-24T15:00:00+02:00"
    state.offer_slots(AppointmentKind.AI, [slot])

    state.validate_booking(AppointmentKind.AI, slot, explicitly_confirmed=True)

    assert state.booked_start is None


def test_appointment_end_requires_timezone_aware_iso_value() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        appointment_end("2026-09-24T15:00:00")

    assert appointment_end("2026-09-24T15:00:00+02:00") == ("2026-09-24T15:30:00+02:00")


def test_public_state_does_not_export_metadata_or_unbooked_offers() -> None:
    state = CallState(
        metadata={
            "kunden_id": "K-1",
            "room": "room-1",
            "TELEFONNUMMER": "+491234",
        }
    )
    state.set_outcome(Outcome.INTERESSIERT)
    state.offer_slots(AppointmentKind.AI, ["ai|2026-09-24T15:00:00+02:00"])

    public = state.as_public_flow()

    assert "metadata" not in public
    assert "offered_slots" not in public
    assert public["outcome"] == "interessiert"


def test_call_identifiers_are_bound_to_job_metadata() -> None:
    state = CallState(metadata={"kunden_id": "K-1", "room": "room-1"})

    assert state.require_call_binding() == ("K-1", "room-1")

    missing = CallState(metadata={})
    with pytest.raises(ValueError, match="call binding"):
        missing.require_call_binding()


def test_booked_start_is_normalized_to_berlin_timezone() -> None:
    state = CallState(metadata={"kunden_id": "K-1", "room": "room-1"})
    instant = datetime(2026, 9, 24, 13, 0, tzinfo=ZoneInfo("UTC"))
    slot = f"ai|{instant.isoformat()}"
    state.offer_slots(AppointmentKind.AI, [slot])

    state.confirm_booking(AppointmentKind.AI, slot, explicitly_confirmed=True)

    assert state.booked_start == "2026-09-24T15:00:00+02:00"


def test_final_outcome_and_booking_must_match() -> None:
    state = CallState(metadata={"kunden_id": "K-1", "room": "room-1"})
    state.set_outcome("termin")

    with pytest.raises(ValueError, match="confirmed human booking"):
        state.validate_final()

    state.set_outcome("abgelehnt")
    state.validate_final()
