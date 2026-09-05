#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: bootstrap-project.sh --name NAME --purpose PURPOSE --system-summary SUMMARY \
  --command LABEL=COMMAND [--command LABEL=COMMAND ...] [--stack STACK] \
  [--linear-team TEAM] [--apply --confirm]

Prints a project-foundation plan by default. With --apply --confirm, writes
only missing baseline files. Existing files are never changed.
USAGE
}

project_name=""
project_purpose=""
project_summary=""
project_stack="unspecified"
linear_team=""
commands=()
apply=false
confirm=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --name) project_name="${2:-}"; shift 2 ;;
    --purpose) project_purpose="${2:-}"; shift 2 ;;
    --system-summary) project_summary="${2:-}"; shift 2 ;;
    --stack) project_stack="${2:-}"; shift 2 ;;
    --command) commands+=("${2:-}"); shift 2 ;;
    --linear-team) linear_team="${2:-}"; shift 2 ;;
    --apply) apply=true; shift ;;
    --confirm) confirm=true; shift ;;
    --help|-h) usage; exit 0 ;;
    *) printf 'Unknown argument: %s\n' "$1" >&2; usage >&2; exit 2 ;;
  esac
done

if [[ -z "$project_name" || -z "$project_purpose" ]]; then
  printf '%s\n' 'Both --name and --purpose are required.' >&2
  usage >&2
  exit 2
fi
if [[ "$apply" == true && "$confirm" != true ]]; then
  printf '%s\n' 'Refusing to write: --apply requires --confirm.' >&2
  exit 2
fi
if [[ "$apply" == true && -z "$project_summary" ]]; then
  printf '%s\n' 'Refusing to write: --apply requires --system-summary.' >&2
  exit 2
fi
if [[ "$apply" == true && ${#commands[@]} -eq 0 ]]; then
  printf '%s\n' 'Refusing to write: --apply requires at least one --command LABEL=COMMAND.' >&2
  exit 2
fi

summary_lines=0
if [[ -n "$project_summary" ]]; then
  summary_lines="$(printf '%s\n' "$project_summary" | awk 'NF { count += 1 } END { print count + 0 }')"
  if (( summary_lines < 5 || summary_lines > 8 )); then
    printf '%s\n' '--system-summary must contain five to eight non-empty factual lines.' >&2
    exit 2
  fi
fi

for command_entry in "${commands[@]}"; do
  command_label="${command_entry%%=*}"
  command_value="${command_entry#*=}"
  if [[ "$command_label" == "$command_entry" || -z "$command_label" || -z "$command_value" ]]; then
    printf 'Invalid --command value: %s\n' "$command_entry" >&2
    printf '%s\n' 'Use LABEL=COMMAND, for example test=pnpm test.' >&2
    exit 2
  fi
done

repo_root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
cd "$repo_root"
printf 'Project bootstrap plan\n  repository: %s\n  name: %s\n  purpose: %s\n  stack: %s\n' "$repo_root" "$project_name" "$project_purpose" "$project_stack"
printf '  verified commands: %d\n' "${#commands[@]}"
printf '%s\n' '  baseline: AGENTS.md, README.md, docs/project.md, decisions, runbooks, evals, tooling, integrations, .gitignore'

if [[ "$apply" != true ]]; then
  printf '%s\n' 'Dry run only. Re-run with --apply --confirm and verified AGENTS inputs to create missing baseline files.'
  exit 0
fi

mkdir -p docs/decisions docs/runbooks docs/evals
write_missing() {
  local path="$1"
  if [[ -e "$path" ]]; then printf 'Preserved: %s\n' "$path"; return 0; fi
  cat >"$path"
  printf 'Created: %s\n' "$path"
}

write_agents() {
  local agents_tmp command_entry command_label command_value agents_lines
  if [[ -e AGENTS.md ]]; then printf '%s\n' 'Preserved: AGENTS.md'; return 0; fi
  agents_tmp="$(mktemp)"
  trap 'rm -f "$agents_tmp"' EXIT
  {
    printf '# %s agent instructions\n\n' "$project_name"
    printf '## Purpose\n\n%s\n\n' "$project_summary"
    cat <<'EOF'
## Repository map

- `docs/project.md`: product scope and architecture context.
- `docs/decisions/`: durable architecture decisions.
- `docs/runbooks/`: repeatable operations and recovery.
- `docs/evals/`: acceptance criteria and quality evidence.
- `docs/tooling.md`: approved tools and reusable skills.
- `docs/integrations.md`: approved MCP servers and external integrations.

## Sources of truth

- `AGENTS.md`: durable repository rules and exact commands.
- `docs/project.md`: product scope, vocabulary, and architecture context.
- `docs/decisions/`: accepted long-lived technical decisions.
- `docs/runbooks/`: operational and recovery procedures.
- `docs/integrations.md`: integration scope, ownership, and lifecycle.

## Commands

EOF
    for command_entry in "${commands[@]}"; do
      command_label="${command_entry%%=*}"
      command_value="${command_entry#*=}"
      printf -- '- %s: `%s`\n' "$command_label" "$command_value"
    done
    cat <<'EOF'

## Working rules

- Plan before multi-session, cross-module, or architecture-changing work; build directly only for bounded implementation tasks.
- A task is implementation-ready only when its scope and acceptance criteria are explicit.
- Keep volatile status out of this file; use `CONTEXT.md` when present or a dated decision record.

## Skills

- Use the repository's approved setup skill before changing project configuration.
- Planning-only skills may design work but must not create configuration or external resources.
- Consult `docs/tooling.md` for approved project-specific tools; do not copy a general skill inventory here.

EOF
    if [[ -n "$linear_team" ]]; then
      printf '## Linear\n\n- Team: `%s`.\n- A ticket must state the problem, scope, acceptance criteria, owner, and rollout or risk notes before implementation.\n\n' "$linear_team"
    else
      cat <<'EOF'
## Linear

No Linear team is configured for this project. Do not create or modify tickets until the team and required ticket fields are approved.

EOF
    fi
    cat <<'EOF'
## Done

Run every relevant command in **Commands** before reporting completion. Report unavailable checks as gaps, never as success.

## Prohibitions

- Never commit secrets or record credential values in documentation.
- Do not scaffold unapproved components or enable integrations, cloud resources, deployments, or paid services without explicit approval.
- Do not create a cloud agent from a question-only ticket; require a scoped, implementation-ready request.
EOF
  } >"$agents_tmp"
  agents_lines="$(awk 'END { print NR }' "$agents_tmp")"
  if (( agents_lines > 150 )); then
    printf 'Refusing to write: generated AGENTS.md has %s lines; limit is 150.\n' "$agents_lines" >&2
    exit 2
  fi
  mv "$agents_tmp" AGENTS.md
  trap - EXIT
  printf 'Created: AGENTS.md (%s lines)\n' "$agents_lines"
}

write_agents
write_missing README.md <<EOF
# ${project_name}

${project_purpose}

Foundation initialized for the \`${project_stack}\` stack. See \`docs/project.md\` for scope and \`AGENTS.md\` for repository instructions.
EOF
write_missing docs/project.md <<EOF
# Project card

## Purpose

${project_purpose}

## Technical direction

Selected stack: ${project_stack}.

## Open product decisions

- Define target users, core journey, and success criteria before committing to architecture.
- Record material technical decisions in \`docs/decisions/\`.
- Record integration scope, credentials, and ownership in \`docs/integrations.md\` before enabling a connection.
EOF
write_missing docs/decisions/README.md <<'EOF'
# Architecture decisions

Create one dated record for each material, long-lived architecture choice. Include context, decision, alternatives considered, consequences, and verification.
EOF
write_missing docs/runbooks/README.md <<'EOF'
# Runbooks

Document repeatable operational tasks and recovery procedures. State prerequisites, safe execution steps, verification, rollback or escalation, and an owner.
EOF
write_missing docs/evals/README.md <<'EOF'
# Evaluations

Keep acceptance criteria, test scenarios, quality checks, and results here. Tie each evaluation to a user-facing behavior or operational risk.
EOF
write_missing docs/tooling.md <<'EOF'
# Tooling register

Record each approved project skill or development tool with its purpose, owner, configuration location, verification command, and removal path. Do not add credentials or tokens.
EOF
write_missing docs/integrations.md <<'EOF'
# Integration register

Record each approved MCP server or external integration with its purpose, access scope, authentication method without secret values, owner, cost implications, configuration location, verification, and disable procedure.
EOF
write_missing .gitignore <<'EOF'
.env
.env.*
!.env.example
.DS_Store
.idea/
.vscode/
EOF
printf '%s\n' 'Foundation created. Select additional stack-specific commands and integrations through an approved follow-up plan.'
