---
name: rediscover
description: Rethink a system from the need it serves and its hard limits. Use when it has grown too heavy or incremental fixes have stalled.
license: MIT
---
# Rediscover the problem

If the current product had never existed, what would people still need to do?

Follow a real case from the event that starts it to the outcome someone
cares about. Describe success without naming the current machinery. Look for
work people do only because the system makes them do it. Check whose needs
would disappear from view if you optimized for the most visible user.

Challenge the assumption that most limits the possible answers. Could the
whole task disappear? If people export a report to find overdue orders,
try showing those orders where people can act on them. Check whether anyone
also needs the export for an audit.

## Find what actually sets the limit

Separate hard bounds such as latency, capacity, attention, and contracts from
habits nobody has questioned. Do the arithmetic with units. If 1,200 webhooks
arrive in ten seconds and each needs three 80 ms calls in sequence, that is 288
seconds of waiting and at least 29 workers. If the provider allows 20 at once,
adding workers cannot help. Mark which numbers are measured and which are
assumed.

## Try taking things away

Look for a whole responsibility that has outlived its purpose. Trace why it
exists and who depends on it. A quiet path may still protect an old client or
a rare failure. Try the boldest plausible removal in a reversible experiment,
and exercise the condition that once justified the complexity. If you bypass a
cache, replay a burst of concurrent misses and measure what reaches the
database. Check whether the work disappeared or moved to an operator, another
service, or the user.

## Compare before switching

Test the strongest alternative on a case where it and the current approach
would lead to different outcomes. Include the cost of switching. Explain
what becomes possible, what people would lose, and what evidence could
change the decision. Say which guarantees you checked and how to restore what
you removed.

Honor explicit requirements. Get agreement before substituting a different
result, and approval before irreversible cleanup.
