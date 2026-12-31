---
name: t3-code
description: Configure, operate, and troubleshoot T3 Code from live docs and the t3 CLI. Use for settings, t3.json, worktrees, MCP, or docs.
license: MIT
metadata:
  author: William Cygan
  kind: procedure
  maintenance: local
---

# Check live docs and the local binary before guessing

T3 Code moves quickly, especially on nightly builds. Never answer CLI flags,
config keys, or provider limits from memory when you can check the live docs
and the installed `t3` binary.

## Navigate the official docs

T3 Code publishes agent-readable Markdown and JSON endpoints. Fetch with
`curl -sL` instead of scraping HTML:

| Need | Endpoint |
| --- | --- |
| Page index with summaries | `https://t3.codes/docs/llms.txt` |
| One page as raw Markdown | Append `.md` to any docs URL, e.g. `https://t3.codes/docs/t3-json.md` |
| Full docs in one file | `https://t3.codes/docs/llms-full.txt` |
| JSON page index & OpenAPI | `https://t3.codes/docs/api/docs/pages.json` (`openapi.json`) |
| Official workflows guide | `https://github.com/pingdotgg/t3code/blob/main/skills/t3-workflows/SKILL.md` |

Start from `llms.txt` to find the slug, then fetch the specific `.md` page.
Highest-traffic pages:

- Configuration & automation: `t3-json.md`, `project-settings.md`, `tools.md`,
  `keybindings.md`, `workflows.md`
- Everyday work: `permission-modes.md`, `subagents.md`, `composer.md`,
  `source-control.md`, `thread-sidebar.md`, `appearance.md`
- Operations: `cli.md`, `background-service.md`, `remote-access.md`,
  `diagnostics.md`, `usage.md`, `secrets.md`
- Provider quirks: `providers-claude.md`, `providers-codex.md`,
  `providers-antigravity.md`, `providers-opencode.md`, `providers-pi.md`,
  `providers-acp.md`

## Verify against the installed CLI

Docs track the latest release; the host binary is the truth on this machine.
If `t3` is not on `PATH`, check `~/.t3/bin/t3`.

```sh
t3 --version                   # installed build
t3 <subcommand> --help         # exact flags for this version
t3 status                      # background service, T3 Connect, LAN exposure
t3 service status              # daemon health and log path
t3 doctor --dry-run            # preview data-dir and SQLite repairs safely
t3 trace summary --since 30m   # busiest server spans and failures
t3 usage limits                # cached quotas as JSON (never refreshes or spends resets)
```

Real `t3 doctor --fix` or database compaction stops running servers and needs
~2x active database size in free disk space. Confirm before running mutations.

## Change the right owner

### Inside a T3 Code thread

When T3 Code's MCP tools are available (`tool_search` / `tool_call`), prefer
them over editing `~/.t3/userdata/settings.json` directly:

- MCP servers: `t3_mcp_servers_read`, `t3_mcp_server_update`
- Themes and sidebar row layout: `t3_theme_read`, `t3_theme_set`
- Project settings and actions: `t3_project_update`
- Move the current thread into a new worktree: `t3_worktree_handoff` (not `git worktree add`)
- Scheduled tasks and webhooks: `schedule_task`
- User-only logins, tokens, or sudo passwords: `request_secret` (never ask in chat)

### Repository config (`t3.json`)

Put shared workspace defaults and actions in `<repo>/t3.json` with
`"$schema": "https://t3.codes/schema/t3.json"`. Inheritance order (first
non-inherited value wins): UI project override → environment `settings.json` →
`t3.json` → built-in defaults.

- A project can have only one `runOnWorktreeCreate` script and one
  `runOnSettle` script; combine multiple commands into a single action.
- `runOnWorktreeCreate` is skipped for agent-initiated worktrees below
  **Full access**.
- Use `stopOnSettle: true` on dev servers and `script.<id>.run` in
  keybindings to trigger project actions.
- In multi-repo projects, only the root folder's `t3.json` is read; nested
  repo `t3.json` files are ignored.

### Host files (`~/.t3/` or `$T3CODE_HOME`)

| File | Owns | Notes |
| --- | --- | --- |
| `userdata/settings.json` | Environment/server defaults, `mcpServers`, `disabledSkills`, `projectSettingsOverrides`, `usageHistoryRetentionDays`, `workflowsEnabled` | Reloaded on save; active sessions pick up changes on restart. Invalid JSON falls back to defaults. |
| `userdata/keybindings.json` | Shortcuts (`key`, `command`, optional `when`) | Last matching rule wins. Guard custom bindings with `!terminalFocus` so terminal/`tmux` input stays intact. |
| `userdata/client-settings.json` | Per-device UI and confirmation settings | Keep machine-local; do not sync blindly across hosts. |
| `service.env` | Literal `KEY=VALUE` for the background service | No shell expansion; cannot override `PATH` or `T3CODE_HOME`. Run `t3 service restart` after edits. |

## Gotchas that change decisions

- **Protect secrets:** Never print raw tokens, API keys, or auth entries from
  `userdata/settings.json`, `userdata/secrets/`, or `service.env`. Reference
  host env vars as `${ENV_VAR}` and preserve `"valueRedacted": true` or
  `{ "stored": true }` entries.
- **Provider asymmetry:** Environment `mcpServers` layer on top of each
  agent's own config without editing it (Muse Code and Pi do not receive them
  yet). `disabledSkills` works only on Claude, Codex, OpenCode, and GitHub
  Copilot—other agents (including Antigravity) ignore it. If Antigravity
  background commands outlive threads on macOS or Linux, set
  `T3CODE_ANTIGRAVITY_SHARED_PROCESS=0` on that instance.
- **Worktree isolation and cleanup:** Delegating to a worktree starts from
  the current commit—uncommitted edits stay behind. Worktree cleanup is off
  by default; ignored files like `.env` are protected only under **Any local
  files**, and ignored `node_modules` can still be pruned.
- **Workflows (`~/.t3/workflows/*.ts`):** Labs feature (`workflowsEnabled`).
  `T3`, `Effect`, `Schema`, `Option`, `Duration`, and `Schedule` are injected
  globals—never `import` from `effect`, and use erasable TypeScript only (no
  `enum`, `namespace`, or parameter properties). Fetch the official
  `t3-workflows` skill before authoring non-trivial workflows.

## Verify before reporting

Report the exact doc pages and `t3` CLI output backing your answer, the
installed version when checked, and any mismatch between the docs and the
local binary. After config edits, validate JSON syntax and verify reload or
dry-run status without exposing secret values.
