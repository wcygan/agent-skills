---
name: really-fast-reinstall
description: Reinstall this computer's global agent skills from whatever is in this checkout right now, with one fast command that commits, installs, pins dotfiles, and pushes in the background. Use when asked to reinstall, install, refresh, or publish the global skills, or to profile and speed up that install.
---

# Really fast reinstall

An explicit go-ahead to run `just install` covers the catalog commit, dotfiles
pin and commit, global installation, and both pushes. Read this skill to plan
or explain the workflow. To check an earlier run, use `just install --timings`.
Get the go-ahead before starting an install.

1. Run `git status --short` and note what will be committed. The run commits
   every change, including work another session left in progress. Disclose
   that work when requesting approval. Before it commits, the run rewrites
   `catalog-snapshot.json` to match the checkout, so that file can join the
   commit without appearing in the status.
2. Run `just check-full` from the repository root. Proceed once it passes,
   since the installer can start pushing as part of the command.
3. For a fast reinstall, run `just install` and report any pushes still in
   progress. When the requested outcome is to publish the changes, run
   `just install --wait` and report the outcome for both the catalog and the
   dotfiles pin.
4. Include the installed commit, what was replaced or archived, any skill
   listed after `left alone:`, the printed timings, and any warning about an
   earlier publish.

```sh
just install -m "feat: ..."   # with an explicit commit message
just install --full           # rewrite every installed skill
just install --timings        # step timings of recent runs and the last publish
```

## What one run guarantees

- A successful install commits any changes and installs the catalog locally.
  By default, a detached process pushes any outstanding commits and records
  the outcome in `.git/install.push.jsonl`. A failed or interrupted publish
  appears in `--timings` and the next run retries it. With `--wait`, success
  also means the catalog and dotfiles pin have reached their remotes.
- `~/.agents/skills` holds each catalog skill at that commit, unless an entry
  from another source already has that name: a link, or a folder whose
  `SKILL.md` lacks this repository's `github-repo` stamp. Entries from other
  sources are never changed, so the catalog's copy of that skill is not
  installed. The run still succeeds and prints the name after `left alone:`,
  along with any skill whose `~/.claude/skills` entry is something other than
  the link to its installed copy.
- A skill is replaced only when its git tree changed; the others only get the
  new commit written into their `SKILL.md`. `--full` replaces all of them.
- A retired skill is moved to `~/.local/state/dotfiles/agent-skills-archives/`
  and its `~/.claude/skills` link is removed.
- Once the cause of an interruption is resolved, rerun the approved command
  to finish the remaining steps. An unchanged rerun makes no commits and no
  network calls.

The run stops with `Stopped: ...` and a failing exit status when either
repository is off its default branch, another install is running, a skill
holds a symlink, the dotfiles `agent-skills.lock.toml` names another
repository or install directory, or the global directories do not match the
catalog after the install. A run refused because another install is running
has committed and installed nothing; rerun it once the other finishes.

A push that fails or times out stops only a run that waits for its pushes:
`--wait`, or any run on Windows. Any other run has already exited with status
0. Its failed push shows up afterwards in `just install --timings`, which
identifies the repository that still needs publishing, and as
`Warning: the last publish ... failed` at the start of the next run, which
retries it.

Report a refusal or a failed push and resolve its cause through the
documented procedure. If a rejected dotfiles push requires a pull, get
approval first.

## Verify

`./bootstrap.sh agent-skills --check` in dotfiles audits the installed copies
against the pinned commit on GitHub. It takes about nine seconds, so it is not
part of the install; run it after changing `tools/install.py`.

`just verify-install` checks a Lean proof that one run leaves exactly the
catalog's skills under every name no other source holds, never changes an
entry from another source, and leaves nothing for a second run to do. It then
compares the proved model with the script's own planning and install
functions on 3,120 generated situations. Run it after changing
`plan_install`, `plan_links`, `install_tree`, `stamp`, or `archive_retired`;
it needs elan and takes a few seconds.

## Profile

Every run prints its step timings and appends them to
`.git/install.timings.jsonl`. `just install --timings` shows recent runs side
by side. Pushes dominate; the script reuses one SSH connection for ten minutes
through a control socket in `~/.cache/agent-skills`, so the first run after a
pause is slower than the next.

Independent work runs at once: the two pushes beside each other, the pin
commit beside the install, the skill copies beside each other, and the opening
git reads of both repositories. Steps marked `(parallel)` in the timings
overlap others, so the shares can exceed 100%. A push is stopped after 120
seconds (`AGENT_SKILLS_PUSH_TIMEOUT` changes that).

This project-local skill is not part of the published `skills/` catalog.
