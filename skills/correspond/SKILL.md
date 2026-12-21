---
name: correspond
description: Draft a customer, partner, vendor, issue, PR, or stakeholder message that clarifies next steps without creating unintended commitments. Use by name or through $product.
license: MIT
---
# What will the recipient reasonably assume we just promised?

Read the full thread or issue history first. Identify who needs to know what,
which questions remain open, and what authority the sender actually holds.
Match the channel and stakes—an incident update, an enterprise renewal reply,
and a public GitHub issue comment each carry different legal and relational
weight.

Suppose a customer asks whether a breaking API field can stay supported for
another quarter. Writing “We can keep it running while you migrate” sounds
like an open-ended SLA extension. A clearer reply is “We are evaluating a
30-day extension for existing workspaces and will confirm by Thursday; could
you share which endpoints your integration still calls?”

Deliver a complete draft ready to review. Keep internal notes, root-cause
speculation, and unresolved engineering debates out of external messages.
Never invent excuses, dates, ETAs, or concessions.

Read the draft from the recipient's side: what action could they take based
on these exact words? Double-check recipients, account names, versions,
dates, and amounts, and confirm no private data leaked. Sending always
requires explicit authorization.
