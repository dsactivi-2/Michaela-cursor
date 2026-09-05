import pytest

from michaela.backend import (
    BackendConfig,
    FakeEnergyBackend,
    build_idempotency_key,
    extract_slot_ids,
    validate_appointment_kind,
    validate_outcome,
)


def test_validate_outcome_uses_a_closed_set() -> None:
    assert validate_outcome("termin") == "termin"
    with pytest.raises(ValueError, match="unsupported outcome"):
        validate_outcome("success")


def test_validate_appointment_kind_uses_a_closed_set() -> None:
    assert validate_appointment_kind("ai") == "ai"
    with pytest.raises(ValueError, match="unsupported appointment kind"):
        validate_appointment_kind("sales")


def test_idempotency_key_is_stable_and_operation_specific() -> None:
    first = build_idempotency_key("job-1", "room-1", "result")
    second = build_idempotency_key("job-1", "room-1", "result")
    booking = build_idempotency_key("job-1", "room-1", "booking")

    assert first == second
    assert first != booking
    assert len(first) == 64


def test_extract_slot_ids_ignores_other_kinds_and_invalid_values() -> None:
    payload = (
        '{"slots":["ai|2026-09-24T15:00:00+02:00",'
        '"human|2026-09-24T16:00:00+02:00","ai|not-a-time"]}'
    )

    assert extract_slot_ids(payload, "ai") == ["ai|2026-09-24T15:00:00+02:00"]


def test_backend_config_requires_https_for_remote_hosts() -> None:
    with pytest.raises(ValueError, match="HTTPS"):
        BackendConfig(base_url="http://example.com", webhook_key="secret")

    assert (
        BackendConfig(base_url="http://127.0.0.1:5678", webhook_key="secret").base_url
        == "http://127.0.0.1:5678"
    )


@pytest.mark.asyncio
async def test_fake_backend_records_deterministic_calls() -> None:
    backend = FakeEnergyBackend()
    backend.slots_response = '{"slots":["ai|2026-09-24T15:00:00+02:00"]}'

    result = await backend.get_slots("K-1", "room-1", "ai", days="7")

    assert "ai|2026" in result
    assert backend.calls == [
        {
            "operation": "get_slots",
            "customer_id": "K-1",
            "room": "room-1",
            "kind": "ai",
            "start": None,
            "days": "7",
        }
    ]
