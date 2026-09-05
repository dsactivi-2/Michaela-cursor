import pytest

from michaela.backend import FakeEnergyBackend
from michaela.result import build_final_payload, export_final_result
from michaela.state import CallState


def test_final_payload_requires_explicit_closed_outcome() -> None:
    state = CallState(metadata={"kunden_id": "K-1", "room": "room-1"})

    with pytest.raises(ValueError, match="explicit outcome"):
        build_final_payload(state)


@pytest.mark.asyncio
async def test_final_result_is_exported_once_with_idempotency_key() -> None:
    state = CallState(metadata={"kunden_id": "K-1", "room": "room-1"})
    slot = "ai|2026-09-24T15:00:00+02:00"
    state.offer_slots("ai", [slot])
    state.confirm_booking("ai", slot, explicitly_confirmed=True)
    state.set_outcome("interessiert")
    state.final_results = {"outcome_norm": "interessiert", "pain": "zu teuer"}
    backend = FakeEnergyBackend()

    await export_final_result(state, backend, job_id="job-1")

    assert len(backend.calls) == 1
    call = backend.calls[0]
    assert call["operation"] == "save_result"
    assert call["payload"]["outcome"] == "interessiert"
    assert call["payload"]["room"] == "room-1"
    assert len(call["idempotency_key"]) == 64
