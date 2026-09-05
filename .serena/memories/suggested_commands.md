# Suggested commands

Run commands from the repository root and prefix shell invocations with `rtk` per the global rules.

- `uv sync`
- `uv run pytest`
- `uv run ruff check .`
- `uv run ruff format --check .`
- `uv build`
- `uv run python src/agent.py console` for an intentional provider-backed local voice session
- `lk agent deploy --yes` only after an approved production preflight