# Tech stack

- Python 3.11+
- LiveKit Agents 1.x with LiveKit Inference STT/LLM/TTS providers
- aiohttp for the n8n backend adapter
- uv with committed `uv.lock`
- pytest/pytest-asyncio for deterministic offline tests
- Ruff for linting and formatting
- Docker and `livekit.toml` for LiveKit Cloud deployment
- LiveKit simulations under `simulations/michaela/`