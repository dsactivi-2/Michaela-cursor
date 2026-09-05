from __future__ import annotations

from typing import Any

from .backend import EnergyBackend, build_idempotency_key, validate_outcome
from .state import CallState


def build_final_payload(state: CallState) -> dict[str, Any]:
    results = dict(state.final_results or {})
    state.validate_final()
    raw_outcome = state.outcome.value if state.outcome else results.get("outcome_norm")
    if not isinstance(raw_outcome, str):
        raise ValueError("final result requires an explicit outcome")
    outcome = validate_outcome(raw_outcome)
    customer_id, room = state.require_call_binding()
    return {
        "kunden_id": customer_id,
        "room": room,
        "outcome": outcome,
        "results": results,
        "diagnostics": state.journal.snapshot() if state.journal else {},
    }


async def export_final_result(
    state: CallState,
    backend: EnergyBackend,
    *,
    job_id: str,
) -> str:
    payload = build_final_payload(state)
    idempotency_key = build_idempotency_key(job_id, payload["room"], "final-result")
    return await backend.save_result(payload, idempotency_key=idempotency_key)
