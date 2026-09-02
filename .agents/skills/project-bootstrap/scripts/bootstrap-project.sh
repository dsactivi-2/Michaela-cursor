#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: bootstrap-project.sh --name NAME --purpose PURPOSE [--stack STACK] [--apply --confirm]

Prints a project-foundation plan by default. With --apply --confirm, writes only
missing baseline files in the current repository. Existing files are never changed.
USAGE
}

project_name=""
project_purpose=""
project_stack="unspecified"
apply=false
confirm=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --name) project_name="${2:-}"; shift 2 ;;
    --purpose) project_purpose="${2:-}"; shift 2 ;;
    --stack) project_stack="${2:-}"; shift 2 ;;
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

repo_root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
cd "$repo_root"
printf 'Project bootstrap plan\n  repository: %s\n  name: %s\n  purpose: %s\n  stack: %s\n' "$repo_root" "$project_name" "$project_purpose" "$project_stack"
printf '%s\n' '  baseline: AGENTS.md, README.md, docs/project.md, decisions, runbooks, evals, tooling, integrations, .gitignore'

if [[ "$apply" != true ]]; then
  printf '%s\n' 'Dry run only. Re-run with --apply --confirm to create missing baseline files.'
  exit 0
fi

mkdir -p docs/decisions docs/runbooks docs/evals
write_missing() {
  local path="$1"
  if [[ -e "$path" ]]; then printf 'Preserved: %s\n' "$path"; return 0; fi
  cat >"$path"
  printf 'Created: %s\n' "$path"
}

write_missing AGENTS.md <<EOF
# Project instructions

Before architecture or product decisions, read \`docs/project.md\`.

## Project layout

- \`docs/project.md\`: product context and boundaries.
- \`docs/decisions/\`: architecture decision records.
- \`docs/runbooks/\`: operating and incident procedures.
- \`docs/evals/\`: quality and evaluation artifacts.
- \`docs/tooling.md\`: approved project tools and skills.
- \`docs/integrations.md\`: approved MCP servers and external integrations.

## Development

Selected stack: ${project_stack}.

No install, test, lint, typecheck, build, or deployment commands have been verified yet. Add only commands confirmed by the selected stack and package manager.

## Safety

Do not commit secrets. Keep credential values in an approved credential store or local environment configuration excluded by \`.gitignore\`. Do not enable external integrations, deployments, or production access without explicit approval.
EOF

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
printf '%s\n' 'Foundation created. Select stack-specific commands and integrations through an approved follow-up plan.'
