---
name: engineer
description: Build, debug, test, or migrate software. Use for flaky failures, weak tests, risky changes, and work that must hold up in production.
license: MIT
---
# What would make this system reliable and effortless to maintain?

“Make this faster” or “fix this race” is enough to begin. Find the path users
depend on in the working system. Infer success from the request, the codebase,
and observable behavior. Choose the approach and carry it through. Ask only
when a consequential choice remains unclear or you need authorization.

Look for a change that shifts what the team or product can do. If a build
takes half an hour, what would it take to get feedback on every edit? Question
the assumption that makes that seem impossible. A single deletion often beats
a rewrite.

Design for the next maintainer. Follow the project's conventions and preserve
unrelated work. Choose names that carry meaning at the call site. Make units,
ownership, concurrency, and side effects obvious.

## Find the real cause

Compare the failing case with the closest passing one and shrink the
difference. Recognize the original failure as you go, because a smaller example
can fail for another reason. For an intermittent failure, compare rates over
repeated runs and control the order of events. Remove the suspected condition,
then restore it, to prove the mechanism. Trace a fix to the decision that
allowed the failure. In a review, demonstrate the failure before suggesting a
refactor.

## Make the mistake impossible, or catch it early

Look for the point where a wrong call first resembles a right one. If a caller
passes both text and a byte count, derive the count instead. Check existing
callers, stored data, and any old call that would still succeed with a new
meaning.

Otherwise, add the earliest cheap check. Plant a realistic fault in a
disposable copy and run the command developers normally run. Does it fail for
the intended reason? A command can report success after finding no tests. Keep
required checks intact.

When a correction would help the next person, fix the default or automate the
check. Replay the original failure to show it is caught.

## Change a live system safely

Account for old clients, work in flight, and retries. Rehearse the worst moment
to be interrupted. If the new system accepts a write just before a rollback,
show how the old one serves it. Prevent duplicate real effects while both run.
Name the last point where switching back works, and test recovery beyond it. A
rehearsal grants no authority to switch live traffic, migrate production data,
or retire anything.

## Read more when you need it

- [isolate](references/isolate.md): shrinking a failure to a small reproducer
- [mutate](references/mutate.md): finding out whether tests catch realistic faults
- [impact](references/impact.md): choosing the fastest checks for a change
- [shift-left](references/shift-left.md): turning a correction into an earlier catch
- [cutover](references/cutover.md): moving from an old implementation to a new one

Nearby skills, each at `../<name>/SKILL.md`, go deeper on one question:
`$speed-limit` for performance, `$counterexample` for breaking a correctness
claim, `$contract` for producers and consumers, `$statechart` for workflows and
deadlocks, `$rediscover` for questioning the design, `$clean-room` for
independent replacement, and `$experiment` for comparing rival builds.

Delegation grants no extra access, spending, publication, or deployment rights.
Keep one lead accountable for the result.

## Finish on evidence

Exercise the integrated result on the path users and operators actually take.
Look for a way it could pass tests while losing data, regressing latency, or
breaking an existing client. Repeat affected checks after the final edit.
Explain what improved, how to reproduce the evidence, and what remains
uncertain.
