# Skill mechanics and budgets

Skills load through progressive disclosure: on every turn the agent sees only
each skill's name, path, and `description`; it reads `SKILL.md` when a skill
matches the task (or is invoked directly), and opens linked files only when
needed. Design the folder around that loading order.

## Directory layout

```text
my-skill/
├── SKILL.md       # Required metadata and core instructions
├── references/    # Detailed docs loaded on demand (keep one level deep)
├── scripts/       # Executable helpers invoked with --help
├── examples/      # Reference implementations
└── resources/     # Templates, schemas, or static data
```

Keep files inside `references/` one level deep and link to them directly from
`SKILL.md` with a short note saying when to read each file.

## Descriptions and negative triggers

Write `description` in concrete terms so the agent recognizes what the skill
does and when to reach for it. When multiple skills share vocabulary, end
`description` with a single exclusion sentence naming the right alternative in
parentheses:

```yaml
---
name: database-migrations
description: >-
  Creates, validates, and applies PostgreSQL schema migrations using Prisma.
  Use when adding tables, altering columns, or writing migration scripts.
  Don't use for ad-hoc read queries, seed data, or ORM query debugging
  (use the database-query skill instead).
---
```

Keep exclusions brief. Every skill's `description` counts against the shared
customization budget on every turn, so verbose descriptions make a skill the
first candidate for eviction.

## Size limits and token budgets

| Limit | Threshold | Why it matters |
| :--- | :--- | :--- |
| Agent Skills open-standard bounds | `name` <= 64 chars, `description` <= 1,024 chars, body < 500 lines | Portable across harnesses and fits comfortably in a single read. |
| Preloaded body cap (Antigravity) | 24 KB (`24,000` bytes) | Inlined or preloaded bodies are truncated from the bottom past 24,000 bytes; plugin validation warns above this. |
| Per-read file ceiling (Antigravity) | 800 lines or 45 KiB (`46,080` bytes) | On-demand reads stop at this ceiling; content past it needs extra reads and risks being missed. |
| Aggregate customization budget (Antigravity) | 20,000 tokens (shared with subagents, workflows, and MCP tools) | Counts every active skill's name, path, and `description`. When exceeded, the largest items are evicted first, dropping evicted skills to name-only entries. |

## Scripts as black boxes

When a skill bundles scripts in `scripts/`, give each script a clear `--help`
output and instruct the agent to run it instead of reading its source code.
That keeps implementation details out of the conversation context while still
giving the agent deterministic checks and repeatable workflows. Have each
check print what it skipped or could not run, because an agent that never
reads the source will take `0 findings` as a pass.
