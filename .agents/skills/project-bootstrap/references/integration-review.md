# Integration review

Use this review before adding a project skill, MCP server, tool, or external integration.

| Record | Required decision |
|---|---|
| Capability | Concrete project task it enables. |
| Scope | Local repository, development environment, or production system. |
| Data access | Files, services, user data, or production resources it can read or change. |
| Authentication | None, environment-variable reference, local credential store, or OAuth. Never record secret values. |
| Cost and ownership | Billing impact and owning account or team. |
| Configuration | Exact project-local configuration file or approved global location. |
| Lifecycle | How to test, update, disable, and remove it. |

Recommend only candidates that solve a stated project need. Prefer project-local configuration when supported. Do not activate an integration until the user approves its concrete configuration and any credential or OAuth step.

For MCP servers, verify the executable or endpoint, required credentials, available tools, and least-privilege scope before registering it. For skills, inspect their instructions before relying on them. For package tools, use the repository's existing package manager and lockfile.
