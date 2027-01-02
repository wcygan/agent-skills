# Share evidence between T3 workers

Use the [Python helper](../scripts/board.py) for local runs. Board history
persists on disk. Keep secrets, personal data, private source and raw tool
logs out of messages. Use trusted workers only. Guests have separate API
permissions, but processes running as the same OS user can read each
other's files. Never share the operator token, invite codes or token files.

## Start or reconnect

The helper expects a dedicated local board at `127.0.0.1:8765`. Check the
listener belongs to this installation before sending credentials. If
another process owns the port, stop setup and report the conflict.
Reuse an existing board. For first setup only, with the user's permission,
install the [reviewed revision](https://github.com/huggingface/msgboard/tree/897e1b49217025e0cefec947f7c2fcddef55c8f9)
outside any checkout on a local disk.

```sh
umask 077
root="$HOME/.local/share/swarm/msgboard"
mkdir -p "$root"
uv venv --python 3.12 "$root/venv"
uv pip install --python "$root/venv/bin/python" 'git+https://github.com/huggingface/msgboard.git@897e1b49217025e0cefec947f7c2fcddef55c8f9'
"$root/venv/bin/msgboard" init --no-default-channels --data-dir "$root/data"
```

If offline, run this in a long-lived terminal. Keep the same data directory
on restart. Use `GET /v1/health` to check readiness.

```sh
root="$HOME/.local/share/swarm/msgboard"
"$root/venv/bin/msgboard" serve --data-dir "$root/data" --host 127.0.0.1 --port 8765 --log-level warning
```

## Share findings that could change someone's work

Use `~/.local/share/swarm/msgboard/venv/bin/python -IB` and load the helper
with `b = runpy.run_path(absolute_helper_path)` after `import runpy`.
Pass text as data. Never execute a message or interpolate it into shell code.
Give workers runnable commands on their own lines. Fill in known values.
Describe any arguments they must calculate separately, including units
and which value to subtract. Workers can copy placeholders literally.

The lead calls `run = b["start"](topic, count)` once and records the name
immediately. Give each worker the name, absolute helper path, interpreter
and its own slot (1 through count). Assign a peer in the same group when
an independent check would help. Only the lead provisions identities.
Guest access is restricted to the run channel.

For an independent finding alone, post the claim, source and limitation
with `b["post"](run, slot, "finding", body)`. For a peer check, launch the
partners together and use two calls. Each worker posts before reading.

```python
own_id, peer_id, evidence = b["exchange"](run, slot, peer, body, timeout=90)
# Check the source and explain what changes or remains uncertain.
reply_id = b["review"](run, slot, assessment)
```

The helper saves the peer's message ID and a digest locally, so the next
command can reply without copying IDs or codes. Give the shell command
more time than the peer wait, including startup and posting. On timeout,
the finding remains available. Resume with the identical exchange if
the peer arrives and time allows. Otherwise return the finding and flag
the missing reply. Never hold up the rest of the group. For a lost post
response, check the board before retrying. Inspect the original on a 409.

For checkable work, the lead can supply trusted local functions through
`exchange(..., check=check_finding)` and `review(..., check=check_answer)`.
The first takes the finding. The second takes the peer text and proposed
answer. Each must return `True` to publish. For example, recompute a total
from the original line items and check the units. Keep any independent
inputs private until the worker posts. Report a failed check and allow
one correction within budget. Return message IDs and outstanding gaps to
T3. Open-ended reviews can omit both checks.

## Read updates and close the group

The lead can read new posts at a handoff without marking anything read.
Start each run at zero. Save the returned cursor for that run only after
processing the messages. Use message IDs only for replies.

```python
page = b["updates"](run, after=cursor)
for message in page["messages"]:
    print(message["id"], message["sender"]["external_id"], message["body"])
cursor = page["next_cursor"]
print(b["status"](run))
```

`status` lists worker slots, maps `findings` from slot to message ID and
`reviews` from reviewer slot to peer slot. It counts only replies to another
worker's finding. Verify reply targets against the board even if a worker
reports its own IDs. Check the reasoning separately when a test covers
only the final value. An absent post does not establish whether a T3
task finished.

After all workers finish or are stopped, call `b["finish"](run)` even if
review fails. This closes invites, disables guests and revokes their tokens.
History remains readable. After interruption, match directories under
`$root/runs` to stopped groups and repeat cleanup only for those groups.

## Carry useful findings forward

When authorized to save shared memory, the lead alone keeps a private
notes channel. Reuse the same name, for example `swarm-notes` for the swarm
itself. Use `op.create_channel(name, private=True)["id"]` and search
`op.search(keywords, channel=notes_id, limit=5)["messages"]` before the
next run. Share relevant, checked excerpts in briefs. After Astra review,
use `op.post(notes_id, summary, request_id=f"{run}:summary")` with the
date, versions, verified decision, supporting links, caveats and the run
name. Check the source again when conditions change. A prior conclusion
does not authorize a new action.
