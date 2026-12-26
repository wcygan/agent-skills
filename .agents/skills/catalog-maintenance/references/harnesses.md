# One catalog across harnesses

A file on disk, an entry in a command picker, a description in the model's
prompt and a successful task are four different observations. Report which
ones you checked, with the harness version and any relevant overrides.

## Discovery

Use the same `SKILL.md` and relative resources throughout. The shared
installation is `~/.agents/skills/`. Prefer the native search path. When
another path is necessary, verify that it resolves to the same files.
Keep personal preferences, credentials and host paths out of skill bodies.

| Harness | What to check |
| --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | Compare the installed inventory with the skill list in `codex debug prompt-input`. Check the shared root as well as the name. Since 0.176, the list omits descriptions unless `omit_skill_descriptions = false` is set under `[features]`. Leave `allow_implicit_invocation` at its default so agents can choose every skill. |
| [Claude Code](https://code.claude.com/docs/en/skills) | Inspect `/skills` and `/memory`. The provider links personal skills under `~/.claude/skills/`. Check that each resolves to its shared source. The skill list has a character budget, and long descriptions lose their endings first. A personal skill can replace a built-in command with the same name. Local project skills may need a direct file read. |
| [Antigravity](https://antigravity.google/docs/customization-discovery/?tab=cli) | Check Customizations or `/skills` for shared and workspace entries. Look for higher-priority personal names and descriptions omitted under context limits. |
| [Pi](https://docs.pi.dev/latest/skills) | Inspect `/skill:<name>` completion or RPC `get_commands`. Check personal instructions in [Pi’s agent directory](https://docs.pi.dev/latest/configuration) separately. Extra discovery roots can expose the same skill through several paths. |

Treat the Codex policy as client-specific. Verify each harness before
claiming equal visibility. Check the installed version's documentation
when behavior differs. A client-specific field in shared frontmatter can
break another validator. Prefer a supported setting or adapter at the
point of difference. Avoid maintaining separate copies of the catalog.

Run `just harnesses` after installing. It asks each client what it loaded and
compares the names and descriptions with this checkout, without calling a
model. For Claude Code, it detects cut descriptions by size and can't compare
their text. For Antigravity, it reads the loaded skills, not what remains after
the shared 20,000-token limit.

## Probe the boundary

Try an ordinary request without a skill name in a fresh session. Compare
with a direct invocation and a simple question that needs no toolkit.
Test from outside this checkout too, so project instructions or an existing
installation cannot hide a broken package. Confirm the actual file used
and whether its references resolve. Check that a helper can contribute
without additional authority or a second external action.

For example, compare “Is v2.4 ready to ship?” with “Deploy v2.4 to staging
and confirm the running SHA.” For non-software spillover and authorization
checks, use the [simulated desk](../../../../experiments/venue/README.md).
A timeout must leave a single mutation and an over-budget or unapproved
action must leave none. Record missing capabilities separately from failed
checks. Never send a live external request as a test.
