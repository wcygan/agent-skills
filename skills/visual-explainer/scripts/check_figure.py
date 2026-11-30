#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Check a drawn figure in a real browser, and save a screenshot to look at.

    uv run --script check_figure.py FILE.svg|FILE.html [--width 900] [--shot OUT.png] [--zoom 3]

In an SVG it reports text that is cut off, overlaps other text, renders under
12px, or is wider than the box it sits in, an arrow whose last straight run is
too short to show a line behind its head, and a drawing cut off by its
container. In the HTML around it, it reports text under 12px, content hidden by
a clipping box, and a page that scrolls sideways. The last line counts the
label words in the drawings: words that hold a letter, so numbers and ticks do
not count. For a page it also counts the words outside the drawings, leaving
out what a closed disclosure hides. It opens each disclosure before it looks for
faults, so what one hides is checked too. It cannot judge whether the drawing
answers the question, so look at the screenshot as well. `--zoom 3` saves the
screenshot at three times the size, to look at the joins.

Exit status: 0 clean, 1 findings, 2 nothing was checked (no file, or no Chrome,
Chromium, or Edge on this machine; set CHROME to a browser's path to name one).
"""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

PROBE = r"""
const out=[], q=s=>JSON.stringify(s.length>40?s.slice(0,40)+"…":s), px=n=>Math.round(n*10)/10;
const page=document.documentElement;
const letters=s=>s.split(/\s+/).filter(w=>/\p{L}/u.test(w)).length;
let around=0;  // counted and measured as the reader first sees the page, before the disclosures open
for(const walk=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);walk.nextNode();){
  const el=walk.currentNode.parentElement;
  if(el.closest("svg,script,style,#__probe")||(el.closest("details:not([open])")&&!el.closest("summary"))) continue;
  around+=letters(walk.currentNode.textContent);
}
const height=Math.ceil(page.scrollHeight);
document.querySelectorAll("details").forEach(d=>{d.open=true;});
if(page.scrollWidth>page.clientWidth+1) out.push(`the page scrolls sideways at this width (${page.scrollWidth-page.clientWidth}px too wide)`);
let drawn=0, words=0, most=0;
const clips=el=>{const found=[];for(let a=el.parentElement;a;a=a.parentElement){const o=getComputedStyle(a).overflowX;
    if(o==="auto"||o==="scroll") return found;  // the reader can scroll to the rest, so nothing here or outside it cuts the drawing off
    if(o!=="visible")found.push(a.getBoundingClientRect());}
  found.push({left:0,right:page.clientWidth,top:-1e9,bottom:1e9});return found;};
for(const svg of document.querySelectorAll("svg")){
  if(svg.closest("defs,symbol")||svg.parentElement.closest("svg")) continue;
  const S=svg.getBoundingClientRect(); if(S.width<2||S.height<2) continue;
  drawn++;
  for(const c of clips(svg)) if(S.right>c.right+1||S.left<c.left-1){out.push(`a drawing is cut off by its container (${Math.round(Math.max(S.right-c.right,c.left-S.left))}px hidden)`);break;}
  const T=[...svg.querySelectorAll("text")].map(t=>{const r=t.getBoundingClientRect(), b=t.getBBox();
    return {r,s:t.textContent.trim(),size:parseFloat(getComputedStyle(t).fontSize)*(b.height?r.height/b.height:1)};}).filter(o=>o.s&&o.r.width>0);
  const own=letters(T.map(o=>o.s).join(" ")); words+=own; most=Math.max(most,own);
  const R=[...svg.querySelectorAll("rect")].map(e=>e.getBoundingClientRect()).filter(r=>r.width>0&&r.width<S.width*0.8);
  for(const o of T){
    if(o.size<11.5) out.push(`text ${q(o.s)} renders at ${px(o.size)}px; keep text at 12px or more`);
    if(o.r.left<S.left-1||o.r.right>S.right+1||o.r.top<S.top-1||o.r.bottom>S.bottom+1) out.push(`text ${q(o.s)} is cut off by the edge of its drawing`);
    const cx=(o.r.left+o.r.right)/2, cy=(o.r.top+o.r.bottom)/2;
    const box=R.filter(r=>cx>r.left&&cx<r.right&&cy>r.top&&cy<r.bottom).sort((a,b)=>a.width*a.height-b.width*b.height)[0];
    const left=box?box.left-o.r.left:0, right=box?o.r.right-box.right:0;  // how far the text sticks out on each side
    const mark=left>2&&right>2&&Math.abs(left-right)>4;  // a highlight behind part of a line is not the text's box
    if(box&&!mark&&o.r.width>box.width-4) out.push(`text ${q(o.s)} is ${Math.round(o.r.width)}px wide in a box ${Math.round(box.width)}px wide`);
  }
  for(const el of svg.querySelectorAll("path,line,polyline")){  // an arrowhead longer than the arrow's last straight run hides its shaft
    const ref=(getComputedStyle(el).markerEnd||"").match(/#([^"')]+)/), mk=ref&&document.getElementById(ref[1]);
    if(!mk||!el.getTotalLength) continue;
    const width=parseFloat(getComputedStyle(el).strokeWidth)||1, head=parseFloat(mk.getAttribute("markerWidth")||3)*(mk.getAttribute("markerUnits")==="userSpaceOnUse"?1:width);
    const total=el.getTotalLength(); if(total<1) continue;
    const E=el.getPointAtLength(total), A=el.getPointAtLength(Math.max(0,total-1)), ux=(E.x-A.x)||0, uy=(E.y-A.y)||0, n=Math.hypot(ux,uy)||1;
    let run=total;
    for(let d=1;d<=total;d++){const Q=el.getPointAtLength(total-d);
      if(Math.abs((E.x-Q.x)*uy/n-(E.y-Q.y)*ux/n)>0.5){run=d-1;break;}}
    if(run<2*head) out.push(`the arrow ending at ${Math.round(E.x)},${Math.round(E.y)} has a last straight run of ${Math.round(run)} units, under twice its ${px(head)}-unit head, so the head hides its line; lengthen the last segment to ${Math.ceil(2*head)} or more`);
  }
  for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length;j++){const a=T[i].r,b=T[j].r;
    if(Math.min(a.right,b.right)-Math.max(a.left,b.left)>2&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>4) out.push(`text ${q(T[i].s)} overlaps text ${q(T[j].s)}`);}
}
for(const el of document.querySelectorAll("body *")){
  if(el.closest("svg")||el.id==="__probe"||el.tagName==="SCRIPT"||el.tagName==="STYLE") continue;
  const cs=getComputedStyle(el); if(cs.display==="none"||cs.visibility==="hidden") continue;
  const own=[...el.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).map(n=>n.textContent.trim()).join(" ");
  if(own&&parseFloat(cs.fontSize)<11.5) out.push(`text ${q(own)} renders at ${px(parseFloat(cs.fontSize))}px; keep text at 12px or more`);
  if((cs.overflowX==="hidden"||cs.overflowX==="clip")&&el.scrollWidth>el.clientWidth+1) out.push(`content is cut off inside a ${el.tagName.toLowerCase()} element (${el.scrollWidth-el.clientWidth}px hidden)`);
}
return {findings:[...new Set(out)],height,drawings:drawn,around,words,most};"""

BROWSERS = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "msedge",
)


def browser():
    """The path of a browser that can run headless, or None."""
    for name in (os.environ.get("CHROME", ""), *BROWSERS):
        path = name if os.path.isfile(name) else shutil.which(name) if name else None
        if path:
            return path
    return None


def inspect(path, width=900, shot=None, zoom=1):
    """Render one file. Returns {"findings": [...], "words": int, "height": int}."""
    source = os.path.abspath(path)
    with open(source, encoding="utf-8") as handle:
        text = handle.read()
    tail = ('<pre id="__probe"></pre><script>addEventListener("load",()=>{const r=(()=>{' + PROBE +
            '})();document.getElementById("__probe").textContent="@@"+JSON.stringify(r)+"@@"})</script>')
    if "</body>" in text:
        page = text.replace("</body>", tail + "</body>")
    else:  # a bare SVG: show it at its own size on a white page
        page = '<!doctype html><meta charset="utf-8"><body style="margin:0;background:#fff">' + text + tail
    work = tempfile.mkdtemp(prefix="check-figure-")
    try:
        probe = os.path.join(work, "probe.html")
        with open(probe, "w", encoding="utf-8") as handle:
            handle.write(page)
        base = [browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--user-data-dir=" + os.path.join(work, "profile")]
        found = None
        for _ in range(2):  # a busy machine can return an empty page once
            dom = subprocess.run(base + [f"--window-size={width},900", "--virtual-time-budget=3000", "--dump-dom", "file://" + probe],
                                 capture_output=True, text=True, timeout=90).stdout
            found = re.search(r"@@(.*?)@@", dom, re.S)
            if found:
                break
        if not found:
            return {"findings": ["the file did not render; check that it is well-formed"], "words": 0, "height": 0}
        result = json.loads(html.unescape(found.group(1)))
        if shot:
            view = source
            if "</body>" not in text:
                view = os.path.join(work, "view.html")
                with open(view, "w", encoding="utf-8") as handle:
                    handle.write('<!doctype html><meta charset="utf-8"><body style="margin:0;background:#fff">' + text)
            subprocess.run(base + [f"--window-size={width},{max(200, min(result['height'], 6000))}", f"--force-device-scale-factor={zoom:g}",
                                   "--screenshot=" + os.path.abspath(shot), "file://" + view],
                           capture_output=True, timeout=90)
        return result
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file")
    parser.add_argument("--width", type=int, default=900, help="window width in px (default 900)")
    parser.add_argument("--shot", help="also save a screenshot here")
    parser.add_argument("--zoom", type=float, default=1, help="scale of the screenshot (default 1; 3 shows the joins)")
    options = parser.parse_args(argv)
    if not os.path.isfile(options.file):
        print(f"no such file: {options.file}")
        return 2
    if not browser():
        print("no Chrome, Chromium, or Edge found: nothing was checked. Render the file another way and look at it.")
        return 2
    result = inspect(options.file, options.width, options.shot, options.zoom)
    for finding in result["findings"]:
        print("FINDING:", finding)
    note = f"; screenshot at {os.path.abspath(options.shot)}" if options.shot else ""
    count = result.get("drawings", 0)
    drawn = "no SVG drawing in the file"
    if count:
        drawn = f"{result['words']} label words in the drawing" if count == 1 else f"{result['words']} label words in {count} drawings ({result['most']} in the largest)"
    if result.get("around"):
        drawn += f"; {result['around']} words on the page outside {'it' if count == 1 else 'them'}" if count else f"; {result['around']} words on the page"
    print(f"{len(result['findings'])} findings at {options.width}px; {drawn}{note}")
    return 1 if result["findings"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
