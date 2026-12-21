---
name: prepare
description: Gather and verify prerequisites for a deploy, launch, app-store or compliance submission, or operational event before the critical moment. Use by name or through $operate.
license: MIT
---
# What missing secret, permission, or artifact would block us at launch time?

Read the target platform's or reviewer's current requirements—deploy target,
app-store checklist, SOC 2 intake, DNS/TLS setup, or launch runbook—and
check which rules apply to this exact release. Gather everything already
accessible and prioritize items with slow turnaround, such as signing keys,
quota increases, or IAM approvals.

Suppose a team prepares a production deploy and an enterprise security
packet. The build succeeds locally, yet production lacks a newly added
environment variable and the architecture diagram linked in the security form
lives in a private repo folder reviewers cannot open. Check real access and
environment parity early; changing permissions, provisioning secrets, or
submitting externally requires explicit authorization.

Assemble a ready-to-use package in the exact format needed at execution
time, keeping secrets and credentials out of shared copies and chats. Flag
missing artifacts, expiring tokens or certificates, and unverified
assumptions plainly.

Dry-run the final step without committing externally: can the target build,
environment, or reviewer actually open the artifact, resolve every required
variable, and verify it matches the intended release?
