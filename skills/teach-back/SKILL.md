---
name: teach-back
description: Have a learner explain a system, invariant, or product design in their own words and surface gaps through realistic teammate or user questions. Use by name or through $learn.
license: MIT
---
# Could a teammate act safely on this explanation alone?

Begin with the learner's own explanation. If they have not given one yet,
set up a concrete listener—an on-call teammate, a junior engineer, or a
customer—and the decision that listener must make. Let the learner speak
before offering a model version.

Suppose an engineer says, “Customer uploads are safe because we replicate
the bucket continuously to a second region.” Playing an on-call teammate,
ask: “A bug just ran `DELETE` across a tenant's prefix ten minutes ago—how
do we restore those files?” That exposes the difference between live
replication (which faithfully copies deletions) and versioned or immutable
backups.

Pick follow-ups that pressure-test the exact guarantee a real listener would
rely on. Respect honest boundaries when the learner distinguishes solid
principles from live config values they would rightly verify in code.

Highlight clearly what a teammate could now execute accurately and where
they could still make a costly mistake, then invite another pass so the
learner can repair the explanation in their own words.
