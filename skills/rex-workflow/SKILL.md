---
name: rex-workflow
description: Organize work in the Rex terminal multiplexer. Use for project sessions, parallel agents, status checks, reusable layouts, Lua automation, and remote hosts.
license: MIT
compatibility: Requires the Rex CLI. Command help is available through `rex COMMAND --help`. Rex also provides a CLI skill via `rex skill setup`.
metadata:
  author: William Cygan
  version: "0.1.0"
---

# Rex workflow

Make it easy to find the work, see what needs attention, and resume later.
Choose a layout and degree of automation that suit how people will use it.

Verify the target before acting, especially on a remote host. A restored
layout can contain fresh shells. Check the program or its output to
establish progress or failure. A wait timeout alone establishes neither.

When monitoring, follow the requested update schedule. Otherwise, report
meaningful changes and requests for input as they arise.

The [Rex guide](references/workflows.md) has examples for layouts, agent
status, Lua automation, remote control, and keeping a host available.
