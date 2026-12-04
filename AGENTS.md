**Give agents room to decide.** Apply the [`$freehand`](.agents/skills/freehand/SKILL.md) principle when writing prompts, skills, or rules. Describe the outcome, what matters, and how to recognize success. Leave the approach open wherever possible. When a constraint matters, explain why.

Get approval before committing or publishing. Before asking to run `just install`, disclose all pending changes. It stages the whole checkout, updates global skills, commits the dotfiles pin, and pushes both repositories.

On macOS, use Playwright’s bundled headless shell for automated browser checks and the built-in browser for interactive inspection. Launching desktop browser binaries from sandboxed commands can crash them.
