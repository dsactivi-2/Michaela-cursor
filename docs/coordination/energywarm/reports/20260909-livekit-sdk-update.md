# Local LiveKit SDK update — 2026-09-09

Status: **PASS_WITH_GAPS**. The user explicitly requested a fresh import check,
a current-release comparison, and a local update in this project.

| Package | Before | After |
| --- | --- | --- |
| livekit-agents | 1.7.1 | 1.8.0 |
| livekit | 1.1.15 | 1.1.17 |
| livekit-plugins-ai-coustics | 0.3.1 | 0.3.2 |
| livekit-api | 1.2.1 | 1.2.1 |

The current stable Agents release is [1.8.0](https://pypi.org/project/livekit-agents/1.8.0/).
RTC [1.1.18](https://pypi.org/project/livekit/1.1.18/) is newer, but the installed
Agents 1.8.0 package metadata requires `livekit==1.1.17`. The resolver rejected
1.8.0 with RTC 1.1.18 and accepted 1.8.0 with RTC 1.1.17. This update therefore
uses the newest compatible combination. [API 1.2.1](https://pypi.org/project/livekit-api/1.2.1/)
was already current.

## Changes and preservation

- Raised the Agents minimum to `>=1.8.0,<2` in `pyproject.toml`.
- Updated `uv.lock` and synchronized the local `.venv` using uv after a successful dry-run.
- Only the three package versions above changed in the lockfile.
- Preserved all pre-existing Python source and test files, verified against pre-update SHA-256 hashes.
- Dependency manifests in the original and Simulation V3 were identical before the update. V3 was not modified.
- No provider, cloud simulation, telephony, n8n, deployment, Git commit, or tracker action was performed.

## Verification

| Check | Result |
| --- | --- |
| Before: RTC / API / Agents imports | PASS; 0.24 / 0.29 / 1.73 seconds |
| After: RTC / API / Agents imports | PASS; 0.23 / 0.29 / 1.73 seconds |
| After: noise-cancellation / ai-coustics / application imports | PASS; 0.98 / 2.65 / 1.62 seconds |
| Offline pytest, before / after | 79 passed / 79 passed |
| Ruff lint and format, `src tests` | PASS; 19 files formatted |
| Repository-wide Ruff lint and format | WARN; identical before and after |
| `uv pip check` | PASS; all 93 installed packages compatible |
| `uv build --offline` | PASS; wheel and source distribution built |
| `uv sync --locked --offline --dry-run --inexact` | PASS; would make no changes |

The repository-wide Ruff checks report existing I001 and UP017 findings and
formatting differences only in `docs/audits/reconciliation/2026-09-05T220358Z/VERIFY_LOCAL.py`.
That historical audit was preserved. Mypy is not configured in this project.
Live operation was not tested. The earlier import delay did not reproduce.

Temporary backups of the original dependency files, package/source inventory,
reusable check scripts, per-module import logs, before/after check logs, and
build artifacts are in `/private/tmp/livekit-sdk-update-20260909-ealkex6j`.
These temporary files may be cleaned by macOS; this report records the durable result.
