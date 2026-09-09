import json

import offline_guard  # noqa: F401

from michaela.result import build_final_payload
from michaela.state import CallState
from src import agent

packed = agent._pack_dc_results(
    {
        "identitaet": {"bestaetigt": True},
        "_flow": {"identitaet": True, "permission": False},
    }
)
wrong_person = CallState(
    metadata={"kunden_id": "synthetic-comparison", "room": "offline-comparison"}
)
wrong_person["identitaet"] = False
wrong_person["abbruch"] = "falsche_person"
try:
    build_final_payload(wrong_person)
    wrong_result = "unexpected success"
except ValueError as exc:
    wrong_result = str(exc)
print(
    json.dumps(
        {
            "permission_false_outcome": packed["outcome_norm"],
            "permission_false_appointment_kind": packed["termin_art"]["termin_art"],
            "wrong_person_export": wrong_result,
        }
    )
)
