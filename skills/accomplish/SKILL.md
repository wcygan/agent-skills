---
name: accomplish
description: Carry an open-ended, multi-step authorized request across external systems or real-world tasks through to a verified result. Use by name or through $operate.
license: MIT
---
# What has to change outside this chat for the request to be truly done?

Infer the end state and real constraints from the request and existing
records. Tackle the step most likely to block completion or expire first—an
approval, quota, vendor slot, or external dependency—before polishing
secondary details. Make routine reversible choices yourself and keep moving
on independent work while waiting on external blockers.

Check what the user actually authorized before taking any external action.
Asking for options or drafts authorizes no purchase, deploy, message, or
booking. When the user sets a cap—budget, environment, target audience, or
deadline—verify live terms against that cap before acting. If current terms
exceed approval, stop and bring the user the exact numbers and a clear choice.

Access to tools, accounts, or payment methods grants no authority beyond the
request. Give each external mutation one owner and never retry an uncertain
submission blindly. After a timeout or ambiguous response, inspect the
authoritative system record first so you never create a duplicate order,
ticket, booking, or deploy.

Verify the finished state in the system that owns it. Report what succeeded
with checkable references, what remains pending or uncertain, and any
requested future check that could not be scheduled.
