from __future__ import annotations

from dataclasses import dataclass, field

from michaela.backend import FakeEnergyBackend, extract_slot_ids
from michaela.result import export_final_result
from michaela.state import CallState


@dataclass(slots=True)
class ConversationHarness:
    state: CallState = field(
        default_factory=lambda: CallState(
            metadata={"kunden_id": "K-TEST", "room": "room-test"}
        )
    )
    backend: FakeEnergyBackend = field(default_factory=FakeEnergyBackend)

    async def offer(self, kind: str, slots: list[str]) -> None:
        self.backend.slots_response = str({"slots": slots})
        response = await self.backend.get_slots("K-TEST", "room-test", kind)
        self.state.offer_slots(kind, extract_slot_ids(response, kind))

    async def book(self, kind: str, slot_id: str, *, confirmed: bool = True) -> None:
        self.state.validate_booking(kind, slot_id, explicitly_confirmed=confirmed)
        await self.backend.book_slot(
            "K-TEST",
            "room-test",
            kind,
            slot_id,
            idempotency_key="booking-test-key",
        )
        self.state.confirm_booking(kind, slot_id, explicitly_confirmed=confirmed)

    async def finish(self, outcome: str) -> None:
        self.state.set_outcome(outcome)
        self.state.final_results = self.state.as_public_flow()
        await export_final_result(self.state, self.backend, job_id="job-test")
