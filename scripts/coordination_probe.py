"""Read shared coordination files and write one report in the owning repository."""

import argparse
import hashlib
import json
import os
from datetime import UTC, datetime
from pathlib import Path

SUPERVISOR = Path("/Users/activi/Documents/ChatGPT/EnergyWarm Supervisor")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--setup-session", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    registry = json.loads((SUPERVISOR / "PROJECTS.json").read_text())
    project = next(p for p in registry["projects"] if Path(p["path"]).resolve() == root)
    hashes = {}
    for name in (
        "PROJECTS.json",
        "README.md",
        "PLAN.md",
        "DECISIONS.md",
        "CONTRACTS.md",
        "OPERATIONS.md",
        "ACCEPTANCE.md",
    ):
        hashes[name] = hashlib.sha256((SUPERVISOR / name).read_bytes()).hexdigest()
    now = datetime.now(UTC)
    report = {
        "checked_at": now.isoformat(),
        "assessment": "PASS",
        "role": project["role"],
        "own_project": str(root),
        "supervisor_root": str(SUPERVISOR),
        "scope": "SETUP_SESSION_FILESYSTEM_ONLY"
        if args.setup_session
        else "CURRENT_PROJECT_SESSION",
        "codex_thread_id": os.environ.get("CODEX_THREAD_ID"),
        "shared_hashes": hashes,
        "provider_calls": False,
        "note": "This proves access only from the executing process/session; it does not grant future sessions access.",
    }
    directory = root / "docs/coordination/energywarm/reports"
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / (now.strftime("%Y%m%dT%H%M%S%fZ") + "-access.json")
    with path.open("x") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    assert json.loads(path.read_text()) == report
    print(
        json.dumps(
            {
                "assessment": "PASS",
                "role": project["role"],
                "scope": report["scope"],
                "report": str(path),
            }
        )
    )


if __name__ == "__main__":
    main()
