# Agent Skills

Build a **Product, Design, and Engineering** toolkit that helps agents ship
high-quality, easy-to-use, and easy-to-maintain applications across Codex,
Claude Code, Antigravity, and Pi—with general-purpose utility as a natural
byproduct. From an ordinary request that names no skill, a fresh agent should
find the right one, respect its limits, and verify the result without knowing
how this repository works.

Apply [freehand](skills/freehand/SKILL.md) to every instruction you write.
Give the agent the outcome, constraints, and decision-changing failure modes
it cannot discover on its own. Leave the method open. Drop scaffolding,
ceremony, or synthetic benchmark fluff that does not change agent decisions.
Prefer improving an existing skill over adding another name for the same job.

## Let agents find the right skill

Every skill is available for agents to choose. Hide none behind a toolkit, a
by-name rule, or a client's opt-out setting. Expect models to get better at
choosing, and give them what they need to do it well.

The name and description are all an agent sees before it chooses. Codex may
show the name alone, so make the name describe the job. Say what the skill
does, then “Use when…” with the situation as a user would recognize it. Keep
it within 140 characters, because Claude Code may cut the rest. Check that a
new name doesn't replace a client's built-in command.

Add a skill after giving the same direction in real work at least twice, or
when it supplies knowledge or a tool the model lacks. Archive skills that go
unused.

`$product`, `$design`, `$engineer`, `$investigate`, `$operate`, and `$learn`
lead broad work and point to related skills. An agent can go straight to any
skill without them.

## Work from the checkout

- `skills/<name>/SKILL.md` is the portable source. Keep one body across
  harnesses. Isolate client differences in discovery and installation.
- `.agents/skills/` is for maintaining this repository. Read
  [catalog-maintenance](.agents/skills/catalog-maintenance/SKILL.md) for
  skill design, compatibility, validation, and releases. Open the file
  directly if your client omits it from its skill list. Claude Code's
  `.claude/skills` links to the same directory.
- Dotfiles owns machine setup, global agent instructions
  (`config/agents/AGENTS.md`), the pinned revision, and recovery. Installed
  copies may be older than this checkout. Never edit them as source.

Check `git status --short` first. Preserve unrelated work. Run the focused
check, then `just check`. For behavior or routing changes, probe realistic
requests and neighboring cases where choosing the skill would be wrong.

## Publication is separate

Get approval before committing or publishing. Disclose all pending changes
before requesting or using approval for `just install`. It stages the whole
checkout, installs the catalog, commits the dotfiles pin, and pushes both
repositories. Even a local maintenance edit can be published by this command.

On macOS, use Playwright’s bundled headless shell for automated browser
checks and the built-in browser for interactive inspection. Launching
desktop browser binaries from sandboxed commands can crash them.
