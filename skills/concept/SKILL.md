---
name: concept
description: Develop a promising product or feature idea into a coherent, testable concept that a team can recognize, scope, and build on. Use by name or through $product.
license: MIT
---
# What belongs inside this product—and what stays out?

Define the concrete change in the user's workflow that makes the idea worth
switching to. Make the concept sharp enough that a designer and an engineer
can independently use it to choose between two reasonable proposals.

Consider a “deploy preview” feature for backend services. In the core flow,
every pull request spins up an isolated endpoint seeded with masked fixture
data, posts the URL in the PR check, and tears it down on merge. That single
promise clarifies URL lifetimes, auth defaults, and why persistent production
state stays out of scope.

Walk through one representative end-to-end flow with realistic inputs and
states, then stress-test the concept against an awkward edge case—such as a
PR containing a destructive schema migration or a webhook pointing to a
third-party callback URL.

Deliver the concept with enough concrete surface (flow, boundaries, and
success criteria) to evaluate. Name one tempting expansion you would leave
out and explain which part of the core promise it would dilute.
