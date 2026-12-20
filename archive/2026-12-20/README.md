# Retired skills, 20 December 2026

[This bundle](catalog.tar.gz) preserves the eight retired packages from
[43e60b9](https://github.com/wcygan/agent-skills/tree/43e60b9d78d176b4ebc7a1342e1426635bd15169).
The [inventory](skill-inventory.json) records descriptions, licenses, and
catalog digests. The [manifest](manifest.json) records the bundle checksum
and the exact source revision.

- Brief and Visual Explainer include the generator, gallery, visual tools,
  and their tests. The original justfile includes the gallery recipes.
- Design Loop, Deep Research, and Relational Databases retain their packaged
  references and license notices.
- The Rex workflow conventions mentioned by older dotfiles are in
  `skills/rex-workflow/references/workflows.md` inside the archive.
- Verify Behavior and Experiment preserve the original guidance on testing
  real builds and comparing alternatives.

Only tracked inputs are included. The snapshot describes the source revision
and lets you check individual packages. The bundle omits unrelated skills.

## Recover a package

From the repository root, extract into a fresh directory outside skill
discovery. This example validates the restored tools without replacing any
files in the active catalog.

```sh
destination="$(mktemp -d)"
tar -xzf archive/2026-12-20/catalog.tar.gz -C "$destination"
(cd "$destination" && python3 -m unittest discover -s tests)
```

To reactivate one skill, copy its complete directory from the extracted
`skills/` tree into an unused slot in the active catalog. Restore any
supporting tools, tests, and notices, update the README, then run
`just catalog-snapshot` and `just check`.
