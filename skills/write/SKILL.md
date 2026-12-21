---
name: write
description: Write a finished RFC, product spec, guide, release post, or prose piece for a particular reader, purpose, and decision. Use by name or through $product.
license: MIT
---
# What makes the next paragraph worth reading?

Start from who is reading, what they need to decide or do, and what they
already know. Find the concrete claim, change, or problem in the source
material that justifies the piece. Lead with what matters to the reader
before unpacking background history.

Consider a deprecation guide for an API endpoint. For engineers on call, the
useful opening is “`POST /v1/charges` stops accepting requests on October 1;
replace it with `POST /v2/payments` using the mapping below.” The migration
diff belongs near the top; the architectural history behind v2 can wait.
Verify every endpoint, flag, date, and behavior against the actual codebase
before writing it as fact.

Deliver a complete, ready-to-use piece in the requested format. Use concrete
nouns and verbs rather than vague filler. Preserve the author's intent, make
non-goals explicit when writing specs, and mark any unverified detail that
still needs confirmation.

Read from first line to last as the target reader. Close missing logical
links, verify that the ending delivers on the opening promise, and tighten
any passage that slows the reader without adding clarity.
