# Agent Skills

Make a short request enough to get good work across Codex, Claude Code,
Antigravity and Pi. A fresh agent should find the right skill, understand
its limits and verify the result without knowing how this repository works.

Apply [freehand](skills/freehand/SKILL.md) when writing instructions.
Give the agent the outcome, constraints and evidence of success. Leave the
method open. Prefer improving an existing skill over adding another name
for the same job.

## Work from the checkout

- `skills/<name>/SKILL.md` is the portable source. Keep one body across
  harnesses. Isolate differences in discovery and installation.
- `.agents/skills/` is for maintaining this repository. Read
  [catalog-maintenance](.agents/skills/catalog-maintenance/SKILL.md) for
  skill design, compatibility, validation and releases. Open the file
  directly if your client omits it from its skill list. Claude Code's
  `.claude/skills` links to the same directory.
- Dotfiles owns machine setup, the pinned revision and recovery. Installed
  copies may be older than this checkout. Never edit them as source.

Check `git status --short` first. Preserve unrelated work. Run the focused
check, then `just check`. For behavior changes, exercise a realistic request
and a neighboring case where choosing the skill would be wrong.

## Publication is separate

Get approval before committing or publishing. Disclose all pending changes
before requesting or using approval for `just install`. It stages the whole
checkout, installs the catalog, commits the dotfiles pin and pushes both
repositories. Even a local maintenance edit can be published by this command.

On macOS, use Playwright’s bundled headless shell for automated browser
checks and the built-in browser for interactive inspection. Launching
desktop browser binaries from sandboxed commands can crash them.
