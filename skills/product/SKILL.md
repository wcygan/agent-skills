---
name: product
description: Decide what to build, cut, or do first. Use for ideas, scope, naming, a short deadline, or a request that may hide another problem.
license: MIT
---
# What is worth building, and why now?

Start from the user's real problem, the business constraint, and the cost of
building the wrong thing. A feature request often carries a hidden solution. If
support exports orders to bulk-refund failed renewals in a spreadsheet, what
stops them from refunding in the app? Find an observation that separates the
two framings, and check who else depends on the original request before
dropping it.

Use the context you have to make routine scoping choices. When an unstated
priority could flip the call, show the dividing line or ask the question that
settles it. Separate facts from hypotheses.

## Find ideas that are really different

Ask what every current proposal takes for granted. If they are all better setup
wizards, consider a live sandbox before credentials, or a command that infers
the schema from one sample. Picture the user's flow for each and the hard
constraint it relies on. If two would lead the team to build the same thing,
keep the sharper one. Finish with the smallest test that shows which idea holds.

## Give the idea an edge

State the one change in someone's workflow that makes it worth switching. It
should let a designer and an engineer independently reject the same proposal.
Walk through one real case and one awkward one. Name a tempting expansion you
would leave out, and why.

## Choose what comes first

Look for work that unblocks others, protects a deadline that can't move, or
buys information that makes other work unnecessary. A thirty-minute SSO fix
that frees three waiting partners beats four hours of polish, unless those
partners are waiting on legal anyway. Say what gets deferred and what that
costs. Check the one estimate the ranking depends on.

## Read more when you need it

- [brainstorm](references/brainstorm.md): widening a set of ideas
- [name](references/name.md): products, features, commands, and APIs

Nearby skills, each at `../<name>/SKILL.md`: `$decide` for choosing between
options, `$write` for specs and pitches, `$investigate` for testing a premise,
and `$design` for shaping the experience.

## Land the call

Recommend one direction. Show why the strongest alternative loses and what new
fact would change your view. In a spec, check claims against actual product
behavior, state non-goals, and flag every open detail that needs an owner. A
request for advice or a draft grants no authority to publish, promise dates,
contact customers, spend money, or commit changes.
