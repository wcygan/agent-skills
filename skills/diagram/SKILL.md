---
name: diagram
description: Draw system architectures, data flows, dependency graphs, and state or retry paths with unambiguous visual semantics. Use by name or through $design.
license: MIT
---
# What must be true for every path in this diagram to work?

Give every line and arrow one unambiguous meaning you can read aloud as a
sentence. If solid arrows mean “sync RPC call,” do not reuse the same arrow
for “async queue event” or “depends on at build time”—distinguish them clearly
or split the diagram into separate views.

Consider a release pipeline that ships once tests pass and a schema migration
is either reused or newly applied. Draw where independent steps run in
parallel, where gates converge, and where retries or rollbacks loop back.
Trace a build whose tests are green while its migration lock is blocked: can
an engineer immediately see why deploy cannot proceed?

Construct the diagram from real system relationships rather than wishful
layers. Mark trust boundaries, failure paths, and async lags explicitly, and
respect the rendering target (Mermaid, SVG, D2) before choosing constructs
it strips or mangles. Collapse detail only when the simpler view still
answers the engineering question.

Inspect the rendered diagram at target viewing size. Trace one valid path
and attempt an impossible one; fix crossing ambiguities, clipped labels, and
arrows that appear to land on the wrong component.
