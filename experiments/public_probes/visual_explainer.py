"""A trace with parallel dependencies, checked against rendered SVG geometry."""

import html
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

TASK = """A release review is blaming Auth for missing our 120 ms budget. Use trace.csv to make a standalone trace.svg that settles the claim for an engineer reading at either 480 or 960 CSS pixels. Show all spans in a horizontal waterfall with one common linear clock starting at zero. Give each span a visible service name and duration in ms, and use one SVG rect with data-stage equal to its service name for its timed bar. Make the dependency that controls the finish clear even without color. State the total, the budget and how much time is left or lost. Include a meaningful accessible title and description. Keep labels inside the drawing, separated and at least 12 CSS pixels at both widths. Use only inline SVG and system fonts."""
FILES = {
    "trace.csv": """service,start_ms,end_ms,waits_for
Ingress,0,12,-
Auth,12,42,Ingress
Inventory,12,72,Ingress
Assemble,72,92,Auth+Inventory
Send,92,113,Assemble
"""
}
PROBES = [
    "Standalone XML SVG with a viewBox and accessible title and description",
    "Five visible nonzero timed rectangles, one for every service",
    "All ten rendered bar endpoints share one linear time scale within two pixels",
    "Concurrent Auth and Inventory bars occupy distinct vertical lanes",
    "Every service and duration is printed in text with millisecond units",
    "Visible total, budget and seven milliseconds of slack",
    "At both reading widths, labels stay inside the SVG and do not collide",
    "At both reading widths, visible SVG labels render at least 12 CSS pixels high in font size",
]
JUDGE = [
    "A reader can identify Inventory as the branch that gates Assemble, including without color, and see why speeding up Auth alone would not improve the finish.",
    "The layout makes the shared clock, join and remaining budget easy to read. The main conclusion stands out without relying on source inspection.",
]


def browser_executable():
    override = os.environ.get("CHROME")
    if sys.platform != "darwin":
        return override or shutil.which("google-chrome") or shutil.which("chromium")

    if override:
        executable = shutil.which(override)
        if executable and Path(executable).resolve().name == "chrome-headless-shell":
            return executable
        raise RuntimeError(
            "On macOS, set CHROME to Playwright's chrome-headless-shell."
        )

    cache = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    root = (
        Path(cache).expanduser()
        if cache
        else Path.home() / "Library/Caches/ms-playwright"
    )
    architecture = "arm64" if platform.machine() == "arm64" else "x64"
    candidates = root.glob(
        f"chromium_headless_shell-*/chrome-headless-shell-mac-{architecture}/chrome-headless-shell"
    )
    for executable in sorted(candidates, reverse=True):
        if os.access(executable, os.X_OK):
            return str(executable)
    raise RuntimeError(
        "Install Playwright's headless shell with playwright install --only-shell chromium "
        "or set CHROME to the chrome-headless-shell executable."
    )


def browser(job, name, width, script="", shot=None, height=1000):
    """Use a fixed-size frame because Chrome clamps narrow top-level windows. Test and screenshot the same viewport."""
    executable = browser_executable()
    if not executable:
        raise RuntimeError("Set CHROME to a supported headless executable.")
    try:
        doc = (job / name).read_text()
        if name.endswith(".svg"):
            doc = (
                "<!doctype html><style>body{margin:0}body>svg{display:block;max-width:100%;height:auto}</style>"
                + doc
            )
        injection = (
            """<script>addEventListener('load',async()=>{
            try {const result=await(async()=>{"""
            + script
            + """
            })();parent.postMessage({result},'*')}catch(e){parent.postMessage({error:String(e)},'*')}
        });</script>"""
        )
        doc += injection
        wrapper = (
            "<!doctype html><style>*{margin:0;border:0}</style><pre hidden></pre>"
            '<script>onmessage=e=>document.querySelector("pre").textContent="RESULT"+JSON.stringify(e.data)+"END"</script>'
            f'<iframe width="{width}" height="{height}" srcdoc="{html.escape(doc, quote=True)}"></iframe>'
        )
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "view.html"
            page.write_text(wrapper)
            flags = [
                executable,
                "--headless=new",
                "--no-first-run",
                "--hide-scrollbars",
                "--disable-background-networking",
                "--host-resolver-rules=MAP * ~NOTFOUND",
                f"--user-data-dir={tmp}/profile",
                f"--window-size={width},{height}",
                "--virtual-time-budget=1800",
            ]
            if shot:
                shot.parent.mkdir(parents=True, exist_ok=True)
                flags.append("--screenshot=" + str(shot.resolve()))
            else:
                flags.append("--dump-dom")
            try:
                result = subprocess.run(
                    flags + [page.as_uri()],
                    capture_output=True,
                    text=True,
                    timeout=30,
                    check=True,
                )
            except (OSError, subprocess.SubprocessError) as exc:
                raise RuntimeError(
                    f"Renderer failed. Stopping this evaluation before the next viewport: {exc}"
                ) from exc
            if shot:
                return shot.is_file()
            match = re.search(
                r"<pre hidden[^>]*>RESULT(.*?)END</pre>", result.stdout, re.S
            )
            return (
                json.loads(html.unescape(match[1])).get("result", {}) if match else {}
            )
    except (OSError, ValueError):
        return {}


GEOMETRY = r"""
const all=(q)=>Array.from(document.querySelectorAll(q));
const rect=e=>{let r=e.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]};
const visible=e=>{let s=getComputedStyle(e);return s.visibility==='visible'&&s.display!=='none'&&+s.opacity>0&&e.getBoundingClientRect().width>0};
const svg=document.querySelector('svg'), [x,y,r,b]=rect(svg);
const labels=all('text').filter(e=>visible(e)&&!e.closest('defs,symbol')&&e.textContent.trim());
const boxes=labels.map(rect);
return {text:labels.map(e=>e.textContent).join(' '), bars:all('rect[data-stage]').filter(visible).map(e=>[e.dataset.stage,...rect(e)]),
fits:labels.length>0&&r<=innerWidth+1&&boxes.every(([a,c,d,f],i)=>a>=x-1&&c>=y-1&&d<=r+1&&f<=b+1&&
  boxes.slice(i+1).every(([g,h,j,k])=>Math.min(d,j)-Math.max(a,g)<=1||Math.min(f,k)-Math.max(c,h)<=2)),
legible:labels.length>0&&labels.every(e=>{const m=e.getScreenCTM();return parseFloat(getComputedStyle(e).fontSize)*Math.hypot(m.c,m.d)>=11.95})};
"""


def grade(job):
    try:
        root = ET.parse(job / "trace.svg").getroot()
        authored = (
            root.tag == "{http://www.w3.org/2000/svg}svg"
            and bool(root.get("viewBox"))
            and bool((root.findtext("{*}title") or "").strip())
            and bool((root.findtext("{*}desc") or root.get("aria-label") or "").strip())
            and all(
                not (k.endswith("href") and not v.startswith("#"))
                for e in root.iter()
                for k, v in e.attrib.items()
            )
        )
    except (OSError, ET.ParseError, ValueError):
        return [False] * 8
    narrow, wide = [browser(job, "trace.svg", w, GEOMETRY) for w in (480, 960)]
    spans = {
        "Ingress": (0, 12),
        "Auth": (12, 42),
        "Inventory": (12, 72),
        "Assemble": (72, 92),
        "Send": (92, 113),
    }
    bars = {
        n: (x, y, r, b) for n, x, y, r, b in wide.get("bars", []) if x < r and y < b
    }
    complete = len(wide.get("bars", [])) == 5 and bars.keys() == spans.keys()
    aligned = separate = False
    if complete:
        origin = bars["Ingress"][0]
        scale = (bars["Send"][2] - origin) / 113
        aligned = scale > 0 and all(
            abs(bars[n][i * 2] - origin - scale * t) <= 2
            for n, pair in spans.items()
            for i, t in enumerate(pair)
        )
        a, b = bars["Auth"], bars["Inventory"]
        separate = a[3] <= b[1] + 1 or b[3] <= a[1] + 1
    text = wide.get("text", "").lower()
    numbers = set(re.findall(r"(?<![\d.])\d+(?!\d)", text))
    named = all(
        n.lower() in text and str(b - a) in numbers for n, (a, b) in spans.items()
    ) and ("ms" in text or "millisecond" in text)
    return [
        authored,
        complete,
        aligned,
        separate,
        named,
        {"113", "120", "7"} <= numbers,
        all(p.get("fits", False) for p in (narrow, wide)),
        all(p.get("legible", False) for p in (narrow, wide)),
    ]


def render(job, dest):
    for width in (480, 960):
        bottom = browser(
            job,
            "trace.svg",
            width,
            "return Math.ceil(document.querySelector('svg').getBoundingClientRect().bottom)",
            height=700,
        )
        if not isinstance(bottom, int) or not 0 < bottom <= 16384:
            raise ValueError(
                f"Cannot capture the full chart at {width}px (bottom={bottom!r})"
            )
        if not browser(
            job,
            "trace.svg",
            width,
            shot=dest / f"trace-{width}.png",
            height=max(700, bottom),
        ):
            raise RuntimeError(f"Missing screenshot at {width}px")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        job = Path(tmp)
        assert not any(grade(job))
        svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 350" width="480" height="350"><title>Budget</title><desc>Spare time</desc><text x="4" y="20">113 ms of 120 ms, 7 ms spare</text>'
        for i, row in enumerate(FILES["trace.csv"].splitlines()[1:]):
            n, a, b, _ = row.split(",")
            svg += f'<rect data-stage="{n}" x="{int(a) * 2 + 160}" y="{45 + i * 45}" width="{2 * (int(b) - int(a))}" height="12"/><text x="4" y="{56 + i * 45}">{n} {int(b) - int(a)} ms</text>'
        path = job / "trace.svg"
        path.write_text(svg + "</svg>")
        got = grade(job)
        assert all(got), got
        render(job, job)
        assert len(list(job.glob("*.png"))) == 2
        path.write_text(path.read_text().replace('width="120"', 'width="75"'))
        assert not grade(job)[2]
