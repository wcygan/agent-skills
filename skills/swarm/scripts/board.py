"""Local msgboard handoffs for trusted workers sharing one OS account."""

from hashlib import sha256
import json
import os
from pathlib import Path
import re
import secrets
import tempfile
import time

import httpx
from msgboard.client import Client

ROOT = Path.home() / ".local/share/swarm/msgboard"
URL = "http://127.0.0.1:8765"


def _token(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_mode & 0o077:
        raise PermissionError(f"Expected a private credential file: {path}")
    return path.read_text().strip()


def _client(path, **options):
    # Never send local credentials through an environment proxy.
    return Client(URL, _token(path), transport=httpx.HTTPTransport(), **options)


def lead():
    """Only the lead opens the board operator's session."""
    return _client(ROOT / "data/operator.token")


def _directory(run):
    if not re.fullmatch(r"run-[0-9a-f]{12}", run):
        raise ValueError("Invalid run name")
    return ROOT / "runs" / run


def _slot(slot):
    if type(slot) is not int or not 1 <= slot <= 10:
        raise ValueError("Use a worker number from 1 to 10")
    return slot


def _name(run, slot):
    return f"{run}-w{_slot(slot):02d}"


def start(topic, count):
    """Lead only. Open one private channel and return its non-secret run name."""
    _slot(count)
    run = "run-" + secrets.token_hex(6)
    directory = _directory(run)
    directory.mkdir(mode=0o700, parents=True)
    try:
        with lead() as op:
            channel = op.create_channel(run, private=True)["id"]
            op.post(channel, topic, request_id=f"{run}:topic")
            for slot in range(1, count + 1):
                invite = op.create_invite(
                    role="guest", channels=[channel], agent_name=_name(run, slot),
                    expires_in_seconds=60, max_uses=1,
                )
                with Client.join(URL, invite["code"], transport=httpx.HTTPTransport(),
                                 max_retries=0) as guest:
                    path = directory / str(slot)
                    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                    with os.fdopen(fd, "w") as f:
                        f.write(guest.token)
        return run
    except BaseException:
        finish(run)
        raise


def finish(run):
    """Close invitations and retire even a guest whose join response was lost."""
    directory = _directory(run)
    if not directory.exists():
        return
    names = {_name(run, slot) for slot in range(1, 11)}
    try:
        with lead() as op:
            owner = op.me()["id"]
            for invite in op.invites():
                if not (invite["created_by"]["id"] == owner
                        and invite["kind"] == "agent" and invite["role"] == "guest"
                        and invite["agent_name"] in names):
                    continue
                # Closing first serializes with a racing join. The returned
                # membership includes joins committed since list_invites.
                closed = op.revoke_invite(invite["id"])
                for agent in closed["joined"]:
                    op.update_identity(agent["id"], disabled=True)
                    # Invalidate the old token even if re-enabled later.
                    op.revoke_token(op.rotate_token(agent["id"])["token_id"])
        for slot in range(1, 11):
            (directory / str(slot)).unlink(missing_ok=True)
            (directory / f"{slot}.peer").unlink(missing_ok=True)
        for partial in directory.glob(".peer-tmp-*"):
            partial.unlink(missing_ok=True)
        directory.rmdir()
    except Exception as error:
        raise RuntimeError(f"Retry finish({run!r}) after resolving the error") from error


def post(run, slot, step, body, *, reply_to=None):
    """One stable step name per logical post. Replays must keep the same body."""
    directory = _directory(run)
    name = _name(run, slot)
    with _client(directory / str(slot)) as guest:
        return guest.post(guest.channel_id(run), body, reply_to=reply_to,
                          request_id=f"{name}:{step}")["id"]


def _messages(op, channel, after):
    while True:
        page = op.read(channel, after=after, wait=0)
        yield from page["messages"]
        if not page["has_more"]:
            return
        after = page["next_cursor"]


def updates(run, after=0):
    """Lead only. Read new posts without changing anyone's read position."""
    _directory(run)
    if type(after) is not int or after < 0:
        raise ValueError("Use a nonnegative channel cursor")
    with lead() as op:
        messages = list(_messages(op, op.channel_id(run), after))
    # Sequence numbers are local to the channel. Message IDs are global.
    return {"messages": messages, "next_cursor": messages[-1]["seq"] if messages else after}


def status(run):
    """Lead only. Map slots to finding IDs and reviewers to peer slots."""
    _directory(run)
    names = {_name(run, slot): slot for slot in range(1, 11)}
    findings, authors, reviews = {}, {}, {}
    with lead() as op:
        channel = op.channel_id(run)
        workers = {m["id"]: names[m["external_id"]] for m in op.members(channel)
                   if m["role"] == "guest" and m["external_id"] in names}
        for message in _messages(op, channel, 0):
            slot = workers.get(message["sender"]["id"])
            if slot is None:
                continue
            name = _name(run, slot)
            step = message["request_id"]
            parent = message["reply_to"]
            if step == f"{name}:finding" and parent is None:
                findings[slot] = message["id"]
                authors[message["id"]] = slot
            elif step == f"{name}:review" and parent in authors and authors[parent] != slot:
                reviews[slot] = authors[parent]
    return {"workers": sorted(workers.values()), "findings": findings, "reviews": reviews}


def finding(run, slot, peer, *, timeout=60):
    """Read just the assigned peer's finding, including one posted before startup."""
    directory = _directory(run)
    _slot(slot)
    name = _name(run, peer)
    deadline = time.monotonic() + timeout
    if timeout <= 0:
        raise TimeoutError(f"No time to wait for {name}")
    cursor = 0
    # The SDK adds guest.timeout to the server wait on each read.
    with _client(directory / str(slot), timeout=min(3, timeout), max_retries=0) as guest:
        channel = guest.channel_id(run)
        while (remaining := deadline - time.monotonic()) > 0:
            guest.timeout = min(2, remaining / 2)
            try:
                page = guest.read(channel, after=cursor, wait=min(remaining - guest.timeout, 20))
            except httpx.ReadTimeout:
                # A lost read response is safe to retry at the same cursor.
                continue
            for message in page["messages"]:
                if (message["sender"]["external_id"] == name
                        and message["reply_to"] is None
                        and message["request_id"] == f"{name}:finding"):
                    return message["id"], message["body"]
            cursor = page["next_cursor"]
    raise TimeoutError(f"No finding from {name}")


def _pin(receipt, target):
    # Publish only a closed, complete file. A concurrent retry cannot replace it.
    stream = tempfile.NamedTemporaryFile(
        mode="w", dir=receipt.parent, prefix=".peer-tmp-", delete=False,
    )
    try:
        with stream:
            json.dump(target, stream)
        try:
            os.link(stream.name, receipt)
        except FileExistsError:
            if json.loads(receipt.read_text()) != target:
                raise ValueError("This worker already read a different finding") from None
    finally:
        Path(stream.name).unlink(missing_ok=True)


def exchange(run, slot, peer, body, *, timeout=60, check=None):
    """Post once, read a peer, and keep the reply target across worker commands."""
    receipt = _directory(run) / f"{_slot(slot)}.peer"
    if _slot(peer) == slot or timeout <= 0:
        raise ValueError("Choose another worker and a positive wait")
    if check is not None and check(body) is not True:
        raise ValueError("Finding failed its check")
    own = post(run, slot, "finding", body)
    mid, text = finding(run, slot, peer, timeout=timeout)
    # Pin the exact evidence without keeping a second copy of its text.
    _pin(receipt, [peer, mid, sha256(text.encode()).hexdigest()])
    return own, mid, text


def review(run, slot, body, *, check=None):
    """Reply only to the finding read by exchange. A supplied check must pass."""
    receipt = _directory(run) / f"{_slot(slot)}.peer"
    peer, expected, digest = json.loads(receipt.read_text())
    mid, text = finding(run, slot, peer, timeout=3)
    if mid != expected or sha256(text.encode()).hexdigest() != digest:
        raise ValueError("Peer evidence changed since the exchange")
    if check is not None and check(text, body) is not True:
        raise ValueError("Review failed its check")
    return post(run, slot, "review", body, reply_to=mid)
