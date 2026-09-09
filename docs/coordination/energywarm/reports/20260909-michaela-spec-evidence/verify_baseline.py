"""Record an offline baseline without changing either product tree."""

import argparse
import ast
import hashlib
import json
import os
import subprocess
import tempfile
from datetime import UTC, datetime
from pathlib import Path

ORIGINAL = Path("/Users/activi/Documents/ChatGPT/Livekit agent")
ROOTS = {"original": ORIGINAL, "v3": ORIGINAL.with_name("Livekit agent Simulation V3")}
OUT = Path(__file__).resolve().parent
GUARD = (
    ORIGINAL / "docs/coordination/energywarm/reports/20260909-agent-comparison-evidence"
)


def inventory(root):
    files = [root / "pyproject.toml", root / "uv.lock", root / "AGENTS.md"]
    for directory in ("src", "tests", "simulations", "scripts"):
        files.extend(
            p
            for p in (root / directory).rglob("*")
            if p.is_file()
            and p.suffix in (".py", ".json", ".yaml", ".yml", ".md")
            and "__pycache__" not in p.parts
        )
    return {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(set(files))
    }


def tasks(root):
    tree = ast.parse((root / "src/agent.py").read_text())
    return {
        n.name: hashlib.sha256(
            ast.dump(n, include_attributes=False).encode()
        ).hexdigest()
        for n in tree.body
        if isinstance(n, ast.ClassDef) and n.name.endswith("Task")
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checks", nargs="+")
    parser.add_argument("--run-name", default="baseline")
    options = parser.parse_args()
    result = {
        "started_at": datetime.now(UTC).isoformat(),
        "scope": "direct-user-specification; no ticket claim",
        "roots": {},
    }
    for label, root in ROOTS.items():
        before = inventory(root)
        item = {"root": str(root), "before": before, "tasks": tasks(root), "checks": []}
        result["roots"][label] = item
        with tempfile.TemporaryDirectory(prefix="michaela-spec-") as temp:
            env = {
                k: os.environ[k] for k in ("PATH", "HOME", "LANG") if k in os.environ
            }
            env.update(
                {
                    "PYTHONDONTWRITEBYTECODE": "1",
                    "RUFF_NO_CACHE": "true",
                    "UV_CACHE_DIR": temp + "/uv",
                    "PYTHONPATH": ":".join((str(GUARD), str(root), str(root / "src"))),
                    "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
                }
            )
            commands = {
                "sdk": [
                    "python",
                    "-c",
                    "import offline_guard, importlib.metadata as m, inspect, json; from livekit.agents import AgentTask, AgentSession, RunContext; from livekit.agents.beta.workflows import TaskGroup; print(json.dumps({'livekit-agents': m.version('livekit-agents'), 'TaskGroup': str(inspect.signature(TaskGroup)), 'AgentTask': str(inspect.signature(AgentTask)), 'shutdown': str(inspect.signature(AgentSession.shutdown)), 'start': str(inspect.signature(AgentSession.start)), 'disallow_interruptions': str(inspect.signature(RunContext.disallow_interruptions)), 'run': str(inspect.signature(AgentSession.run))}))",
                ],
                "pytest": [
                    "python",
                    "-c",
                    "import offline_guard, pytest; raise SystemExit(pytest.main(['-p', 'pytest_asyncio.plugin', '-p', 'no:cacheprovider', '-q', 'tests', '--basetemp', "
                    + repr(temp + "/pytest")
                    + ", '--junitxml', "
                    + repr(str(OUT / (label + "-tests.xml")))
                    + "]))",
                ],
                "ruff": ["ruff", "check", "."],
                "format": ["ruff", "format", "--check", "."],
                "ruff-product": ["ruff", "check", "src", "tests"]
                + (["scripts/simulations"] if label == "v3" else []),
                "format-product": ["ruff", "format", "--check", "src", "tests"]
                + (["scripts/simulations"] if label == "v3" else []),
                "repro": ["python", str(GUARD / "repro.py")],
            }
            for name, args in commands.items():
                if options.checks and name not in options.checks:
                    continue
                command = ["rtk", "proxy", "uv", "run", "--no-sync", "--offline", *args]
                run = subprocess.run(
                    command,
                    cwd=root,
                    env=env,
                    text=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    timeout=120,
                )
                prefix = (
                    "" if options.run_name == "baseline" else options.run_name + "-"
                )
                (OUT / f"{prefix}{label}-{name}.txt").write_text(run.stdout)
                item["checks"].append(
                    {
                        "name": name,
                        "command": command,
                        "exit_code": run.returncode,
                        "at": datetime.now(UTC).isoformat(),
                    }
                )
                print(label, name, run.returncode, flush=True)
        item["after"] = inventory(root)
        item["source_preservation"] = "PASS" if before == item["after"] else "FAIL"
    result["tasks_identical"] = (
        result["roots"]["original"]["tasks"] == result["roots"]["v3"]["tasks"]
    )
    result["finished_at"] = datetime.now(UTC).isoformat()
    (OUT / (options.run_name + ".json")).write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
