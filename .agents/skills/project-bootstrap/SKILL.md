---
name: project-bootstrap
description: Decide and, when approved, establish the smallest safe foundation for a new or unstructured software project. Use when a user wants project rules, documentation, a reusable workflow, project-specific skills, MCP servers, tools, or integrations; do not use for ordinary feature work in an established project.
metadata:
  short-description: Design and initialize a project foundation
---

# Project Bootstrap

Choose the smallest bootstrap design that meets the project's actual needs, then implement only the approved local part. Keep advice, local writes, installations, and external activation distinct.

## Phase 1: decide before creating

Inspect the repository and use the stated goal as the starting point. Ask only unanswered questions that can change the recommendation:

1. Is this a new repository, a repository being standardized, or one service/module?
2. What must persist: working rules, project context, an architecture decision, an operational procedure, quality evidence, or an execution plan?
3. Is the workflow one-off, reusable in this repository, reusable across repositories, or intended for a team?
4. Are skills, MCP servers, tools, credentials, external systems, CI, or deployment genuinely needed now?

Select one primary mechanism and only justified complements:

| Need | Mechanism |
|---|---|
| Durable repository rules | Root `AGENTS.md` |
| Module-specific rules | Nested `AGENTS.md` |
| Product context and current architecture | `docs/project.md`, referenced from `AGENTS.md` |
| Long-lived architecture choice | `docs/decisions/` |
| Repeatable operations or recovery | `docs/runbooks/` |
| Agent, prompt, or manual quality evidence | `docs/evals/` |
| Large multi-session change | `PLANS.md` and one living plan |
| Repeatable repository workflow | Repo skill in `.agents/skills/` |
| Cross-repository workflow | User-level skill |
| Session-time context or read-only preflight | Session hook |
| Event-driven external work | Guarded automation, only after explicit scope and approval |

State what is intentionally not recommended yet. Do not prescribe every document, tool, or automation merely because a project is new.

## Phase 2: plan project capabilities

When a repository foundation is warranted, produce a compact plan for the approved scope. Cover repository layout, documentation, commands, CI only when provider and stack are known, and the required verification.

Before generating a root `AGENTS.md`, gather repository-backed inputs: a factual 5–8-line system summary, verified exact commands, the actual folder map, sources of truth, and Linear team details only if Linear is in scope. Do not invent commands, skills, ticket fields, or product claims. Keep volatile status out of `AGENTS.md`; place it in an existing `CONTEXT.md` or a dated decision record instead.

For every candidate skill, MCP server, tool, or integration, read [references/integration-review.md](references/integration-review.md). State purpose, access scope, authentication method without secret values, cost or ownership, configuration location, and lifecycle. Prefer project-local configuration where supported.

## Phase 3: apply only with authorization

Safe local files, package/tool installation, and external or credentialed activation are separate actions. Obtain explicit approval immediately before installations or external actions. Never silently register MCP servers, connect OAuth accounts, create cloud resources, deploy, enable paid services, change global configuration, or write secrets.

For an empty or lightly structured repository, use the deterministic baseline script only after the user approves the exact files:

```bash
bash .agents/skills/project-bootstrap/scripts/bootstrap-project.sh \
  --name "<project name>" \
  --purpose "<one-sentence purpose>" \
  --system-summary "<five to eight factual lines>" \
  --stack "<selected stack>" \
  --command "test=<verified test command>" \
  --apply --confirm
```

Repeat `--command "<label>=<exact command>"` for each supported check. Add `--linear-team "<team>"` only when Linear is approved for the project. Run the script without `--apply` first. It creates only missing files and never overwrites existing files. Use it only when its baseline matches the approved plan; otherwise make targeted edits.

## Verification

Verify the resulting structure. Run only install, test, lint, typecheck, build, CI, or deployment checks supported by the selected stack. Report unavailable checks as gaps. For current Codex-specific configuration, verify exact product behavior using official OpenAI documentation before proposing concrete settings.
