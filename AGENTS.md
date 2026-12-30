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

## Keep a small catalog of distinct skills

Agents choose worse as a catalog grows, and near-duplicates hurt most. In one
study, adding 100 unrelated skills cut the share of needed skills an agent
loaded from 74% to 53%. In another, a similar neighbor took use away from the
original more than three times as often as an unrelated one. Read
[the evidence](.agents/skills/catalog-maintenance/references/evidence.md)
before arguing for an exception, and update it when you learn something new.

**Earn a place.** Add a skill when it supplies something the model lacks: a
tool, a convention, current facts, a hard-won gotcha, or a direction the user
has given in real work at least twice. General advice about thinking well has
rarely beaten a one-line request. Test a candidate against that one line.

**One job, one skill.** Before adding a name, look for the skill a user would
have expected to handle the request. Improve it, or add a reference file to
it. Two skills that fit the same request should usually be one. Keep them apart
when each needs different tools, permissions, or knowledge, as `$blood` and
`$web-design` do.

**Put what matters in the body.** Agents often act without opening a second
file. Keep permissions, judgment, and the check that catches the costly mistake
in `SKILL.md`. Put optional depth in `references/`, one level deep, with a line
saying when to read it. When merging, carry over the specific conditions and
examples that change a decision. Those are what merges lose.

**Name the job.** The name and description are all an agent sees before it
chooses, and Codex may show the name alone. Say what the skill does, then
“Use when…” or “Use for…” in words a user would say. Keep it within 140
characters, because Claude Code may cut the rest. Check that the name doesn't
replace a client's built-in command.

**Retire what goes unused.** Review real use every few months. If a skill has
none, fold its best idea into a neighbor or delete it. Record where it went in
`archive/`, so it can come back if work gets worse without it. Rare use alone
doesn't condemn a skill that holds knowledge the model lacks.

Every skill that remains is available for agents to choose. If one shouldn't
be, it probably shouldn't be in the catalog.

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
