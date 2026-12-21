---
name: web-design
description: Design and build a responsive web application or product page around user tasks, real edge states, and browser verification. Use by name or through $design.
license: MIT
---
# What is the user trying to finish on this screen?

Follow a realistic entry point—including a deep link from a notification or
search result—all the way to completion. What should the user recognize
immediately, what is the primary action, and what evidence helps them trust
it? Reuse the application's existing layout tokens, copy conventions, and
components before introducing new ones.

Give the page a structure earned by its task rather than a generic template.
On a billing settings screen, putting current plan limits, usage meter, and
next invoice total in one scannable header removes three separate clicks.
Keep that comparison coherent on a narrow mobile viewport without hiding
critical numbers behind hover states or horizontal scroll traps.

Build with realistic messy content: long workspace names, zero-item empty
states, slow network loading, validation errors, and failed saves. Preserve
form state on retry and make destructive actions unmistakable.

Open the finished page in a real browser across desktop, narrow mobile, and
the awkward intermediate widths where layouts crack. Complete the primary
flow with both pointer and keyboard, test Back navigation, fix what breaks,
and report any simulated backend actions or untested environments.
