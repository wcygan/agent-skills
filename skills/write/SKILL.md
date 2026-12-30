---
name: write
description: Write, edit, or adapt words for a specific reader or listener. Use for docs, replies, pitches, talking points, or tightening a sentence.
license: MIT
---
# What makes the next paragraph worth reading?

Start from who is reading, what they need to decide or do, and what they
already know. Lead with what matters to them. For engineers on call, a
deprecation guide opens with “`POST /v1/charges` stops accepting requests on
October 1; replace it with `POST /v2/payments`.” The history behind v2 can wait.

Check every endpoint, flag, date, number, and behavior against its source
before stating it as fact. Mark what still needs confirmation. Write in the
requested format and deliver something ready to use.

## Protect the meaning

Read the whole draft before editing. Match the change to the request: a light
edit keeps the argument and its order. Guard the qualifiers that set a
boundary. “In benchmarks on 10k-row tables, queries ran 3x faster” can become
“Queries ran 3x faster on 10k-row tables.” Cutting it to “Queries run 3x
faster” turns a measurement into a promise.

When adapting a piece for another reader or channel, lock down the facts,
scope, dates, and commitments first. If v1 keys break only for EU accounts,
both the CLI warning and the customer email must say so. Each version has to
stand alone, for someone affected and someone who isn't.

## Sound like the author

Study real samples from a similar context. Look for how directly they explain
a failure, how precise they are, and how they handle doubt. Imitate that
rather than catchphrases. An outage notice calls for plainer wording than a
launch post.

## Promise nothing by accident

Read outgoing words as the recipient will. “We can keep it running while you
migrate” sounds like an open-ended extension. Never invent a date, a reason, a
quote, or a concession. Keep internal debate and private data out. A draft is
only a draft: sending or publishing needs explicit approval.

## Read more when you need it

- [correspond](references/correspond.md): messages to customers, vendors, and colleagues
- [persuade](references/persuade.md): making a case to people who disagree
- [pitch](references/pitch.md): asking for one decision in limited time
- [rehearse](references/rehearse.md): practicing against a tough reviewer or audience

Finally, compare the result with its source for shifted certainty, scope, or
commitments. Read it from first line to last as the target reader and cut
whatever slows them down.
