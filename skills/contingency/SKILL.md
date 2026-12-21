---
name: contingency
description: Prepare a concrete fallback or rollback for a launch, deploy, or dependency outage and identify the last safe moment to switch. Use by name or through $operate.
license: MIT
---
# When does our fallback stop being safe or usable?

Target the disruption most likely to put the release or service at risk.
Choose an observable trigger—error rate, migration duration, queue lag, or
upstream status—visible early enough to act. Work backward from when the
fallback must be live, accounting for detection lag, decision ownership,
rollback execution, and communicating with affected users or teams.

Suppose a billing cutover runs at 06:00 UTC with a rollback option via
feature flag. Once the new code writes irreversible ledger rows at 06:15,
flipping the flag at 06:30 leaves half the orders unreadable by the old code.
A late health check gives false comfort after the real point of no return
has already passed.

Spell out who holds authority to trigger the fallback, what exact threshold
justifies switching, and which downstream caches, flags, or customers the
switch affects. Check any cost or expiry for keeping the backup warm, and
get explicit approval before provisioning, flipping live traffic, or
notifying users.

Test the fallback under the actual failure condition it is meant to survive.
A backup worker in the same database cluster helps with app crashes—does it
still help if the primary database itself hits connection exhaustion?
