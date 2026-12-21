---
name: visual-audit
description: Inspect a rendered UI, chart, diagram, or export for misleading representations, layout failures, contrast defects, and accessibility barriers. Use by name or through $design.
license: MIT
---
# Where could the rendered artifact mislead, break, or exclude a user?

Inspect what the user actually receives—not the source code or design file
alone. Trace each decisive claim or action from underlying data or state to
visible headings, labels, marks, interactive states, and DOM reading order.
Reconstruct the takeaway from the rendered view alone and compare against
the source; flag anything unverified.

Two side-by-side latency charts might silently auto-scale to different Y-axis
maxima, making a 2x regression look flat. When a filter or theme toggle
changes the view, inspect legends, axis ticks, contrast ratios, empty
states, and accessible labels after the update.

Exercise the stress conditions that expose hidden failures: narrow mobile
widths, 200% text zoom, long unbroken strings, dark/light themes, print or
PDF export, color-blind / grayscale perception, and keyboard-only navigation
including visible focus rings and screen-reader semantics. Keep checks you
actually ran separate from broad compliance claims.

Lead with defects that change user decisions or block tasks, giving exact
location, viewport or conditions, observed effect, and repro steps. After
fixing, re-run the failing check and confirm an adjacent healthy case stayed
intact.
