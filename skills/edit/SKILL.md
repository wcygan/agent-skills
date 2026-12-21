---
name: edit
description: Revise an RFC, spec, doc, announcement, or draft for clarity, structure, rhythm, and precision without distorting commitments. Use by name or through $product.
license: MIT
---
# Where does this draft slow, confuse, or mislead the reader?

Read the entire piece before touching a sentence. Identify the core claim,
the constraints or guarantees that must survive untouched, and the passages
that give the draft its voice. Protect those as you revise.

Match the edit to what the user asked for. A buried recommendation in an RFC
may call for restructuring the opening; a copy-edit pass keeps the argument
and sequence intact. Whenever paragraphs move, verify that cross-references,
code snippets, and transitions still hold.

Guard the small qualifiers that define technical or commercial boundaries.
“In benchmarks on 10k-row tables, queries ran 3x faster” can tighten to “Queries
ran 3x faster on 10k-row tables.” Cutting it to “Queries run 3x faster”
silently turns a bounded measurement into an unverified universal promise.

Check cadence and scanability, keeping concrete detail and honest doubt
alive instead of sanding everything into corporate prose. Compare the final
revision against the source for shifted certainty, scope, or commitments,
and flag any ambiguity that requires the author's call.
