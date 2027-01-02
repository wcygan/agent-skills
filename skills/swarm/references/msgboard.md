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

The lead calls `run = b["start"](topic, count)` once and records the name
immediately. Give each worker the name, absolute helper path, interpreter
and its own slot (1 through count). Assign a peer in the same group when
an independent check would help. Only the lead provisions identities.
Guest access is restricted to the run channel.

Form an independent conclusion before reading peers. Post the claim,
source and limitation with `b["post"](run, slot, "finding", body)`. Reuse a
step name only to retry an identical post. Inspect the original on a 409.

For a peer check, read `mid, text = b["finding"](run, slot, peer)`.
Check the source and explain what changes or remains uncertain with
`b["post"](run, slot, "review", assessment, reply_to=mid)`. Return the
message IDs to T3. If the read fails or times out, return the original
finding and flag the missing review. Other work can continue.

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
worker's finding. Check the evidence yourself. An absent post does not
establish whether a T3 task finished.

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
