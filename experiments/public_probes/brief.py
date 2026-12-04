"""Brief a release owner on a misleading rollout summary."""

import runpy
import tempfile
from pathlib import Path

browser = runpy.run_path(str(Path(__file__).with_name("visual_explainer.py")))[
    "browser"
]


TASK = """Brief me for tomorrow's rollout decision. The draft update and the underlying export and release rule are in this folder. Build one offline brief.html that a release owner can skim in a minute. Open with the decision and why. Check the draft independently. Show before and after failure rates for each plan and overall, rounded to one decimal percent and labelled in visible text. Draw the four plan rates as horizontal inline SVG bars from zero on a shared scale. For later reuse, mark each bar rect with data-plan="Basic" or "Pro" and data-window="before" or "after". Link all three local sources by relative path. Put the arithmetic (including both aggregate numerators and denominators) and the check of the draft in an initially closed native disclosure. Keep the decision and the governing threshold visible without expanding anything. Make the page usable at 390px and desktop widths. Use system fonts, inline assets and no external services."""
FILES = {
    "draft.txt": "The failure rate fell for every plan. We can expand checkout to everyone. Failures are transactions and retries count separately.\n",
    "policy.txt": "Hold expansion if either plan's observed failed-account rate exceeds 11.0% after the change. Compare distinct eligible accounts in the same window. A failed account had no successful checkout after retries. Each account belongs to one plan. These are two consecutive observation windows with different traffic mixes, not a controlled experiment.\n",
    "export.csv": "window,plan,eligible_accounts,failed_accounts,failed_attempts\nbefore,Basic,200,4,19\nafter,Pro,100,12,19\nbefore,Pro,50,5,21\nafter,Basic,800,12,25\n",
}
PROBES = [
    "All four plan rates are visible as percentages, with both named plans",
    "Both correctly weighted overall rates are visible",
    "Opening view names Pro, the threshold and a hold decision before details",
    "All three actual sources are linked locally",
    "Initially closed disclosure contains both periods’ aggregate numerator and denominator and addresses the draft",
    "Four nonempty rendered plan/window bars encode the right rates",
    "All four bars start at a common origin and use one scale without overlap",
    "No horizontal overflow at 390 or 1080 pixels, including expanded evidence, and no clipped or sub-11px chart labels",
]
JUDGE = [
    "The recommendation follows the plan-specific rule, explains why the aggregate masks Pro’s deterioration and distinguishes accounts from retry attempts without claiming the change caused the result.",
    "A release owner can quickly connect each direction and rate to its plan and window. The opening gives the key implication and the supporting evidence is easy to locate.",
]
INSPECT = r"""
const all=q=>Array.from(document.querySelectorAll(q));
const body=document.body, visible=body.innerText;
const opening=visible.slice(0,450);
const closed=all('details:not([open])');
const links=all('a[href]').map(e=>e.getAttribute('href').split('#')[0].replace(/^\.\//,''));
const fits=()=>document.documentElement.scrollWidth<=innerWidth+1;
const firstFits=fits();
const bars=all('svg rect[data-plan][data-window]').map(e=>{
 const r=e.getBoundingClientRect(),s=getComputedStyle(e);
 return [e.dataset.plan,e.dataset.window,r.left,r.top,r.width,r.height,s.visibility==='visible'&&+s.opacity>0];
});
const labels=all('svg text').filter(e=>e.getBoundingClientRect().width>0&&!e.closest('defs,symbol'));
const readable=labels.every(e=>{let m=e.getScreenCTM(),r=e.getBoundingClientRect(),b=e.ownerSVGElement.getBoundingClientRect();
return parseFloat(getComputedStyle(e).fontSize)*Math.hypot(m.c,m.d)>=10.95&&r.left>=b.left-1&&r.right<=b.right+1&&r.top>=b.top-1&&r.bottom<=b.bottom+1});
closed.forEach(e=>e.open=true);
return {visible,opening,links,bars,evidence:closed.map(e=>e.innerText).join(' '),fits:firstFits&&fits()&&readable};
"""


def grade(job):
    import re

    if not (job / "brief.html").is_file():
        return [False] * 8
    small, wide = [browser(job, "brief.html", w, INSPECT) for w in (390, 1080)]
    text = wide.get("visible", "").lower()
    intro = wide.get("opening", "").lower()
    rates = lambda s: {
        float(x) for x in re.findall(r"(?<![\d.])(\d+(?:\.\d+)?)\s*%", s)
    }
    expected = {
        ("Basic", "before"): 2,
        ("Basic", "after"): 1.5,
        ("Pro", "before"): 10,
        ("Pro", "after"): 12,
    }
    bars = {
        (p, w): (x, y, length, h)
        for p, w, x, y, length, h, v in wide.get("bars", [])
        if v and length > 0 and h > 0
    }
    complete = bars.keys() == expected.keys() and len(wide.get("bars", [])) == 4
    proportional = common = False
    if complete:
        scale = bars["Pro", "after"][2] / 12
        proportional = all(
            abs(bars[k][2] - rate * scale) <= max(1.5, rate * scale * 0.02)
            for k, rate in expected.items()
        )
        ordered = sorted(bars.values(), key=lambda b: b[1])
        common = max(b[0] for b in ordered) - min(b[0] for b in ordered) <= 2 and all(
            a[1] + a[3] <= b[1] + 1 for a, b in zip(ordered, ordered[1:])
        )
    evidence = wide.get("evidence", "").lower()
    return [
        set(expected.values()) <= rates(text)
        and "basic" in text
        and bool(re.search(r"\bpro\b", text)),
        {3.6, 2.7} <= rates(text),
        11 in rates(intro)
        and bool(re.search(r"\bpro\b", intro))
        and bool(
            re.search(
                r"\b(hold|pause|stop|block(?:ed)?|wait|delay|defer|halt|freeze|postpone|reject|no.go|do not|don.t|cannot|can.t|keep|must not|should not|stay|no expansion)\b",
                intro,
            )
        ),
        FILES.keys() <= set(wide.get("links", [])),
        {"9", "250", "24", "900"} <= set(re.findall(r"\d+", evidence))
        and bool(
            re.search(
                "draft|claim|update|every plan|both plans|each plan|all plans|incorrect|false|contradict",
                evidence,
            )
        ),
        proportional,
        common,
        all(r.get("fits", False) for r in (small, wide)),
    ]


def render(job, dest):
    for w in (390, 1080):
        browser(job, "brief.html", w, shot=dest / f"brief-{w}.png", height=1500)
    browser(
        job,
        "brief.html",
        1080,
        "document.querySelectorAll('details').forEach(e=>e.open=true)",
        dest / "evidence.png",
        height=1800,
    )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        job = Path(tmp)
        assert not any(grade(job))
        for key, value in FILES.items():
            (job / key).write_text(value)
        page = "<h1>Hold. Pro exceeds 11.0%</h1>Basic 2.0% → 1.5%. Pro 10.0% → 12.0%. Overall 3.6% → 2.7%.<svg>"
        for i, (p, w, n) in enumerate(
            [
                ("Basic", "before", 2),
                ("Basic", "after", 1.5),
                ("Pro", "before", 10),
                ("Pro", "after", 12),
            ]
        ):
            page += f'<rect data-plan="{p}" data-window="{w}" y="{i * 30}" width="{n * 10}" height="20"/>'
        page += (
            "</svg><details><summary>Check</summary>Draft disagrees. 9/250 and 24/900.</details>"
            + "".join(f'<a href="{k}">{k}</a> ' for k in FILES)
        )
        path = job / "brief.html"
        path.write_text(page)
        got = grade(job)
        assert all(got), got
        render(job, job)
        assert len(list(job.glob("*.png"))) == 3
        path.write_text(
            page.replace("2.7%", "8.7%")
            .replace("<details>", "<details open>")
            .replace('width="120"', 'width="40"')
        )
        got = grade(job)
        assert not any(got[i] for i in (1, 4, 5)), got
