import pytest

from michaela.result import build_final_payload
from tests.conversation_harness import ConversationHarness


@pytest.mark.asyncio
async def test_ai_callback_scenario_needs_a_real_confirmed_slot() -> None:
    harness = ConversationHarness()
    slot = "ai|2026-09-24T15:00:00+02:00"

    await harness.offer("ai", [slot])
    await harness.book("ai", slot)
    await harness.finish("interessiert")

    assert harness.state.booked_start == "2026-09-24T15:00:00+02:00"
    assert [call["operation"] for call in harness.backend.calls] == [
        "get_slots",
        "book_slot",
        "save_result",
    ]


@pytest.mark.asyncio
async def test_human_appointment_scenario_keeps_appointment_kind() -> None:
    harness = ConversationHarness()
    slot = "human|2026-09-25T10:00:00+02:00"

    await harness.offer("human", [slot])
    await harness.book("human", slot)
    await harness.finish("termin")

    assert harness.state.appointment_kind.value == "human"
    assert harness.state.booked_end == "2026-09-25T10:30:00+02:00"


@pytest.mark.asyncio
async def test_rejection_scenario_exports_without_an_appointment() -> None:
    harness = ConversationHarness()

    await harness.finish("abgelehnt")

    payload = harness.backend.calls[-1]["payload"]
    assert payload["outcome"] == "abgelehnt"
    assert "termin_start" not in payload["results"]


@pytest.mark.asyncio
async def test_unoffered_slot_scenario_is_rejected_before_backend_write() -> None:
    harness = ConversationHarness()

    with pytest.raises(ValueError, match="not offered"):
        await harness.book("ai", "ai|2026-09-24T15:00:00+02:00")

    assert harness.backend.calls == []


def test_wrong_person_scenario_cannot_invent_an_outcome() -> None:
    harness = ConversationHarness()
    harness.state.identity = False

    with pytest.raises(ValueError, match="explicit outcome"):
        build_final_payload(harness.state)
