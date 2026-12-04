# Run projects with Rex

A named session (`rex new NAME`) can make a project easy to resume. Windows
separate tasks. Blocks put related work side by side. `--focus=false` keeps
background work from taking focus and `--keep-open` leaves output visible.
A server restart can restore a layout with fresh shells. Preserve anything
needed to resume the programs themselves.

## Parallel agents and status

- Separate blocks can help track concurrent tasks. Agents in the same
  directory share files. Clarify ownership where edits might overlap.
  Separate worktrees can isolate changes when needed.
- Pane-local requests use `REX_SESSION` and `REX_BLOCK`. Prefer an explicit
  target when acting elsewhere. On macOS, access to the login
  Keychain can differ between a Rex pane and a sandboxed command. Check
  which environment is running the program if a task depends on that access.
- Activity and notifications use OSC 7501. Confirm each agent reports status
  with `rex block call -s S -b B program_status` before relying on it. For example,
  `rex wait -s S B --for 30s --json` bounds a wait. After a timeout,
  `rex block call -s S -b B process` can show running state or `last_exit`.

## Layouts, automation and app control

- Save reusable layouts as `rex.action{...}` in `init.lua` with
  `rex.layout.horizontal/vertical/block` and optional `rex.bind`. Set `cwd`
  and `command` on each applicable block, and use
  `exit = { on_completion = false }` to retain finished output. Client
  actions run inside an action's `run`. Apply changes with
  `rex config check` then `rex config reload`.
- Use `rex do setup.lua` for one-off setup and `rex.on(event, fn)` inside
  `rex do` scripts for reactive automation. For shell pipelines use
  `rex events -s S --json` or `rex wait`.
- With Remote Control enabled on the target app, find it with `rex client ls`
  and list available actions with `rex -C CLIENT actions`. Bring a result
  forward with `rex -C CLIENT do session.select session_id=S`.

## Codex sandbox setup

When the user asks to enable workspace-write networking for Rex, set
`network_access = true` in `[sandbox_workspace_write]` and verify the Rex
connection. This grants network access to the whole workspace-write sandbox.

## Always-on host

For work that must survive closing the laptop, run the Rex server on an
always-on machine and connect from other devices. Use `rex hosts add LABEL URL`
and `rex -S LABEL`. Use `rex home set URL` if devices should follow that
server's hosts and shortcuts. A Rex connection has the server account's
authority. Keep Tailscale account restrictions enabled, avoid
`--allow-anonymous`, and account for agents reaching any Rex servers exposed
to the same Tailscale user. Test unattended host recovery separately from
reconnecting a client.

What would demonstrate that the setup works? A layout may need a launch
check. For parallel work, can someone find results and tell who needs input?
For remote continuity, can a second device reconnect to the running task?

Use the [Rex docs index](https://www.superlogical.com/rex/docs/llms.txt) for Lua
APIs and the [Community MCP](https://www.superlogical.com/rex/community-mcp)
(read-only, Discord OAuth for members) for beta behavior the docs omit.
