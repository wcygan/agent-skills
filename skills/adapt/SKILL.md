---
name: adapt
description: Rework a release note, incident notice, spec, or guide for another audience or channel while preserving critical facts and caveats. Use by name or through $design.
license: MIT
---
# What changes when this message hits a different surface and reader?

Identify what the new audience already knows, what action they need to take,
and where they will see it—in-app banner, CLI warning, changelog, docs page,
status page, or customer email. Lock down the facts, affected versions, dates,
and commitments that cannot get dropped in translation. Reconcile conflicting
drafts against primary code or records before adapting.

Imagine adapting a breaking webhook-signature change into a CLI deprecation
warning and an enterprise customer email. A developer running the CLI needs
the exact flag and doc link on two lines; an engineering manager reading
email needs the cutoff date, which workspaces are affected, and the
migration effort. If v1 keys only break for EU accounts, both versions must
preserve that scope.

Tailor ordering, vocabulary, and format to each target channel while keeping
uncertainty, version bounds, and attribution honest. Flag any missing fact
that would force a guess before anyone publishes.

Review each adapted piece standalone, then diff it against the source from
the viewpoint of both an affected user and an unaffected user. Confirm each
reaches the right conclusion even if a link or image fails to load.
