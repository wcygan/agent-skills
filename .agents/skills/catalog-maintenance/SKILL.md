---
name: catalog-maintenance
description: Maintain this repository’s reusable skills. Use to add, merge, retire, or test a skill, or for harness compatibility, the catalog snapshot, and releases.
---

# What will a fresh agent do differently?

Find the request that exposed the gap. Compare the nearest entries in the
[catalog](../../../README.md) and their actual instructions. An ambiguous
description can hide a good skill. A missing capability may belong in an
existing skill, a reusable script or a project convention.

Read [the evidence](references/evidence.md) before adding, merging or retiring
a skill. It explains why the catalog stays small and how to test whether a
skill beats a one-line request.

## Keep one source

Use [freehand](../../../skills/freehand/SKILL.md) for writing. Keep
permissions, judgment and completion criteria in the entry point. Link
supporting files inside the skill so a standalone install can follow them.
Identify optional peers by name and relative sibling path, so a matching plugin
cannot silently take their place and a standalone install has no broken links.

When a skill joins, leaves or merges, update the README example, any skill that
names it, and the dated note in `archive/` together. Run the
[catalog tests](../../../tests/test_readme_catalog.py). Check the [harness guide](references/harnesses.md)
when changing discovery, instructions, links, packaging or installation.

If content comes from an upstream source, check its ownership in
`tools/sync_skills.py` or `skill_catalog/` before editing generated output.
Use `tools/install.py` for publication behavior. The consuming checkout
owns its bootstrap command and pin.

## Show that it works

- Run `just test -p test_readme_catalog.py` for navigation and routing.
  Use the relevant focused tests for tools and installers. For install
  planning changes also compare the Lean model with `just verify-install`.
- For distributable changes, run `just catalog-snapshot` and review the
  diff. A local-only change should pass `just catalog-snapshot-check`
  without changing the snapshot. Run `just check` from the root.
- Use [routing trials](../../../experiments/toolkits.md) for selection
  and outcome checks. Compare the same cases before and after. Keep the
  expected skill name out of the request. Report ties and failures.

## Release only when requested

Follow the [approval boundary](../../../AGENTS.md). Review both worktrees
and the complete provider diff, including untracked files. If approval
doesn't cover everything the installer will stage, resolve that first.
`just check-full` includes a publication dry run. For an approved release
use `just install --wait` to wait for both pushes. Verify both remote heads,
the consumer pin and the installed result with `just harnesses`. Follow the consumer's
`agent-skills-integration` guide for its read-only audit and recovery.
