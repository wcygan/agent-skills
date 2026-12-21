---
name: reversibility
description: Locate where a product, API, or architecture choice becomes costly to undo and design a smaller commitment that preserves options. Use by name or through $product.
license: MIT
---
# At what exact moment does this become a one-way door?

Trace a proposed change forward to the first point where backing out stops
being cheap. What breaks if you reverse it—stored customer data, public URLs,
published SDK types, billing promises, or external integrations—and whose
cooperation would recovery require?

Adding an internal table column behind a feature flag is easy to revert.
Publishing that field in a v1 webhook payload turns it into a public contract
the instant the first customer parses it. Even if you delete the flag the
next day, consumers already depend on the shape and naming.

Compare the cost of preserving optionality against what a smaller step can
actually teach you in time. A private beta with three partner accounts exposes
API ergonomics before locking the schema; a beta that ends after the public
launch deadline protects nothing.

Recommend the smallest commitment that buys decisive learning, the exact
trigger to revisit it, and a concrete walkthrough of rolling back at that
checkpoint—including unrecoverable losses. Keep real commitments inside the
user's authorization.
