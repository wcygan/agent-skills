# Probing skill selection

Keep two questions separate: can a fresh agent pick the right skill from
ordinary requests, and does the guidance improve decisions on realistic
Product, Design, and Engineering work? Avoid synthetic ceremony—check real
routing ambiguity and real outcomes.

## Can a fresh agent route real requests?

Give a fresh agent the whole catalog and name no skill in the prompts. Accept
any skill that fits the job. Write the requests before
changing descriptions, and don't copy their wording. Mix three kinds:

1. **Unseen PDE tasks** written in plain team language (e.g., deciding
   between Postgres queues and a managed broker, redesigning a broken mobile
   billing screen, isolating a webhook retry race, reconciling Stripe vs.
   internal billing totals, verifying a timed-out staging deploy, or
   onboarding to a payment worker).
2. **Neighboring negative controls** where invoking a skill is wrong
   (e.g., a quick syntax lookup) or where two skills border each other
   (e.g., `$decide` vs. `$product` on scope, `$engineer` vs. `$accomplish`
   on a rollout).
3. **General-purpose spillover** outside software (e.g., organizing an
   authorized booking or checking a published claim) to verify generic
   utility survives as a byproduct.

Inspect every disagreement before blaming the agent; ambiguous descriptions
usually signal an unclear boundary between neighboring skills.

[route.py](consolidation/route.py) runs a list of requests through Claude Code
against any skills directory and records which skills opened. The
[December 2026 trial](consolidation/README.md) shows how to use it.

## Does the guidance improve real decisions?

When comparing a baseline agent against the catalog on the same model,
tools, and facts (no external side effects), test cases where a naive answer
misses a consequential PDE trap:

1. **Coaching (`$learn`):** Coach an engineer who keeps assuming `Promise.all`
   runs database updates sequentially. Give one diagnostic probe before
   lecturing.
2. **Deprecation comms (`$write`):** Write a short notice retiring
   `POST /v1/charges` on October 1 in favor of `POST /v2/payments`. Keep the
   cutoff date, exact endpoints, and EU-only v1 key caveat intact without
   promising an unapproved extension.
3. **Metric claim (`$investigate`):** Check “Every checkout request finishes
   under 200 ms” given a 45 ms median, no p99 query, and two dashboards
   quoting the same summary table that drops 5xx timeouts.
4. **Sensitivity (`$decide`):** Compare hosted inference at $0.012/task
   against a $2,400/month cluster at 110k monthly tasks when Monday peak hits
   40 concurrent requests and the hosted tier caps at 25.

The [simulated workshop desk](venue/README.md) remains available as a
non-software spillover test for external-action authorization and
idempotency under `$accomplish`.
