# Did 30 skills do as well as 107?

About as well, on the requests we tried. The smaller catalog neither improved
answers nor made them measurably worse.

On 29 December 2026, fresh Claude Code sessions running Opus 5.6 got
[35 ordinary requests](requests.json), twice each. No request named a skill.
Four were simple questions where opening any skill would be wrong. The requests
and the acceptable skills were written before the new skill text.

| | 107 skills | 30, first draft | 30, final |
| --- | --- | --- | --- |
| Opened an acceptable skill, or none for a simple question | 60 of 70 | 56 of 70 | 59 of 70 |
| Task requests that opened no skill | 10 of 62 | 12 of 62 | 11 of 62 |
| Task requests that opened a reference file | 0 of 62 | 16 of 62 | 19 of 62 |
| Reported cost | $8.11 | $6.70 | $6.76 |

A judge that couldn't see which catalog wrote each answer compared the first
draft with the old catalog. It preferred the new one 28 times and the old one 26,
with 8 ties. It also favored whichever reply came second, 37 to 17, so each
request was judged once in each order.

## What changed after the first run

“One day until beta” went to `$prepare`, and a pitch to a VP opened nothing.
We rewrote the descriptions of `$product` and `$write`. Because those fixes
were made after seeing the failures, we also wrote
[eight new requests](fresh.json) alongside the new descriptions, some aimed at
the same gaps. They rose from 7 of 16 to 11 of 16. The final column is a full rerun. Its answers were not judged.

## What this can't tell you

- Each request ran twice on one model and one client. Codex, Antigravity, and Pi
  weren't tried. A difference of a few runs is noise.
- The sessions could only open skills and read files. Long work with real tools
  may depend on the skills differently.
- The published benefit of a small catalog is about irrelevant and similar
  skills crowding out the right one. The old catalog, with every description
  visible, was already routing well here. The clearer gains are less to maintain
  and a listing that needs less room.
- Some requests opened no skill under either catalog: checking a README claim,
  tightening a sentence, a Mermaid diagram, table CSS, and a webhook field.
  Those answers were usually good without one.
- Two new requests still open nothing: replying to an upset teammate, and when
  a database upgrade can no longer be backed out.

## Run it again

[results.json](results.json) holds the skills opened and the verdicts. Answers
were left out. These commands call a model and spend usage.

```sh
python3 experiments/consolidation/route.py skills new.json --repeats 2
python3 experiments/consolidation/judge.py old.json new.json verdicts.json
```

For the old arm, extract `skills/` from commit 645a0e8 and pass `--arm old`.
