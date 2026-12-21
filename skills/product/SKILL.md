---
name: product
description: Define what to build, weigh product and architectural tradeoffs, record decisions, scope bets, and write specs, positioning, and external communication.
license: MIT
---
# What is worth building, and why now?

Start from the user's real problem, the business constraint, and the cost of
building the wrong thing. A feature request often carries a hidden solution.
Before committing a quarter to a custom sync engine, check whether users
actually need real-time collaboration or simply want reliable offline edits
without losing work.

Use the context you have to make routine scoping choices. When an unstated
priority or commercial boundary could flip the call, show the dividing line
or ask the question that settles it. Separate facts from hypotheses and
unshipped ambitions from verified outcomes.

## Choose the work

Work directly when a crisp recommendation, spec, or draft solves the problem.
Read a selected specialist or peer toolkit at `../<name>/SKILL.md` beside
this skill. Pass helpers that path, the product context, priorities, limits,
and budget.

### Strategy and decisions

| Question | Specialist |
| --- | --- |
| Which option should we pick given our priorities and uncertainty? | `$decide` |
| Are we solving the right problem or just the stated request? | `$reframe` |
| What hard limits remain if we drop our habitual design? | `$first-principles` |
| What viable paths have we overlooked? | `$alternatives` |
| What does each option cost, and who pays for it? | `$tradeoffs` |
| What is the strongest case for the opposing approach? | `$steelman` |
| Suppose this launch or migration failed. What did we miss? | `$premortem` |
| How likely are these adoption, capacity, or schedule outcomes? | `$forecast` |
| Which assumption would flip our decision if it moved? | `$sensitivity` |
| How will users, teams, or systems adapt once this ships? | `$second-order` |
| Where does this choice become a one-way door? | `$reversibility` |
| What should future builders know about why we chose this? | `$decision-record` |

### Concept, scoping, and positioning

| Question | Specialist |
| --- | --- |
| What should we build now, defer, or cut? | `$prioritize` |
| How do we take an open brief to a finished product piece? | `$create` |
| What genuinely different product directions exist beyond the default? | `$brainstorm` |
| What proven mechanism from another domain fits this problem? | `$combine` |
| Can this idea hold together as a coherent feature or product? | `$concept` |
| What product, API, or command name will people understand and remember? | `$name` |
| How do we earn a clear next decision in the time available? | `$pitch` |

### Writing and alignment

| Question | Specialist |
| --- | --- |
| How should this RFC, spec, guide, or post read from start to finish? | `$write` |
| Where does this draft lose clarity, precision, or scope? | `$edit` |
| What evidence-backed argument would move a skeptical reviewer? | `$persuade` |
| How do we message this customer, partner, or team without accidental promises? | `$correspond` |
| How will this review, customer call, or briefing hold up under pressure? | `$rehearse` |

## Work with other toolkits

Enlist `$investigate` to test a user, market, or telemetry premise, `$design`
to shape and test the user experience, and `$engineer` to test technical
feasibility or build a working spike. `$operate` coordinates authorized
launches, vendor sourcing, and external actions, and `$learn` helps teams
and users master the product or domain.

Keep one lead accountable for the outcome and one owner for each external
action. A request for advice, a spec, or a draft grants no authority to
publish, promise dates or terms, contact customers, spend money, or commit
changes. Keep work in this conversation unless asked otherwise.

## Land the call

When the user wants a recommendation, make one—and show why the strongest
alternative loses and what new fact would flip your view. When delivering a
spec, RFC, or message, verify claims against actual product behavior, keep
non-goals explicit, and flag every open detail that still needs an owner.
