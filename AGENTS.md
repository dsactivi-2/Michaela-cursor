# Livekit agent

## Project scope

This repository contains Michaela, StepEnergy's German outbound LiveKit voice
agent. Product behavior and the current architecture are documented in
`README.md`, `docs/current-agent-audit.md`, and `docs/decisions/`.

## Layout

- `src/agent.py`: LiveKit entrypoint, prompts, tasks, and handoffs.
- `src/michaela/`: call state, backend adapter, event journal, result export,
  configuration, and declarative workflow plan.
- `tests/`: deterministic offline tests; they must not call providers or n8n.
- `simulations/michaela/`: LiveKit simulation sources and generated scenarios.
- `docs/`: architecture audit, research, and long-lived decisions.

## Tooling and commands

- Use `uv` and the committed `uv.lock`; do not introduce another Python package
  manager.
- Install or sync: `uv sync`
- Test: `uv run pytest`
- Lint: `uv run ruff check .`
- Format check: `uv run ruff format --check .`
- Build: `uv build`
- Local voice console: `uv run python src/agent.py console`
- Regenerate simulation scenarios with the script documented beside the files
  in `simulations/michaela/`; treat `scenarios.yaml` as generated output.

## Repository rules

- Keep all mutable conversation state call-local. Never add module-global
  customer or session state.
- Route n8n traffic through `src/michaela/backend.py`; do not add ad-hoc webhook
  clients to task classes.
- Export one terminal result through `src/michaela/result.py`; preserve
  idempotency and PII redaction.
- Never invent customer records, tariff values, callback slots, bookings, or
  provider success. Missing bindings must fail closed with a user-safe message.
- Keep credentials in environment variables or provider credential stores.
  Never write secret values to source, tests, fixtures, logs, or documentation.
- Preserve the explicit confirmation and offered-slot checks before booking.
- Add or update deterministic tests for every behavior change.

## External and production safety

- Offline tests and linting are safe by default.
- `console`, `dev`, LiveKit simulations, SIP calls, deployments, and n8n
  operations can use real providers or mutate external systems. Resolve the
  exact target, run the supported preflight or validation, and obtain explicit
  authorization before the write.
- Do not expose real customer PII in simulation files or test output.

## Done criteria

A change is complete only when the relevant deterministic tests pass, Ruff lint
and format checks pass, `uv build` succeeds for packaging changes, and any
affected external contract has been validated separately. Report skipped live
checks as gaps rather than successes.

## EnergyWarm coordination

This project's role is `livekit`. Shared coordination lives in `/Users/activi/Documents/ChatGPT/EnergyWarm Supervisor`. Read `docs/coordination/energywarm/README.md` before cross-stack work; it points to the shared native Linear tracker, accepted contracts and first-session access probe. Write reports only in this project's `docs/coordination/energywarm/reports/`; the supervisor integrates shared decisions. Preserve the existing stack-specific rules above.

## Agent skills

Use `docs/agents/issue-tracker.md`, `docs/agents/triage-labels.md` and `docs/agents/domain.md` for this project's shared EnergyWarm skill configuration. Local stack instructions and existing architecture documents remain authoritative within their scope.
