#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Build and check the example figures of the visual-explainer skill.

    uv run --script tools/visuals.py build     stamp every figure, write the lists and the gallery page
    uv run --script tools/visuals.py check     report anything out of step (no browser needed)
    uv run --script tools/visuals.py render [FILE ...]   lint figures in a local browser

A figure is one SVG file at skills/visual-explainer/examples/<category>/<form>.svg.
Its author writes three things: the claim in <title>, a description in the root
aria-label, and the drawing inside <g class="drawing" data-box="x y width height">.
`build` writes everything else from tools/visuals/look.svg: the style rules the
drawing uses, the arrowheads and icons it refers to, the white ground, the claim
drawn as a heading, and the canvas size. The categories and what each shows are
the rows of the table in SKILL.md.
"""
from __future__ import annotations

import html
import math
import re
import sys
import xml.etree.ElementTree as tree
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILL = "skills/visual-explainer"
LOOK = "tools/visuals/look.svg"
SHIPPED = {
    "SKILL.md", "references/building-svg-figures.md", "references/drawn-figures.md", "references/briefs.md",
    "scripts/check_figure.py", "scripts/change_facts.py", "assets/pull-request-brief.html",
}
PALETTE = {
    "#fff", "#ffffff", "#f5f6f8", "#f4f5f7", "#e6e8ec", "#e3e6ea", "#c9ced6", "#8d95a1", "#626976", "#1b1d21",
    "#17603f", "#bfe3cf", "#e4f4eb", "#8a5a12", "#f1dfc0", "#f9f0e0", "#fbf5ea", "#1d4f91", "#d5e3f6", "#5b3a8c", "#e3d9f3",
}
KEYWORDS = {"none", "currentcolor", "transparent", "inherit"}
PAINTS = {"fill", "stroke", "stop-color", "flood-color", "lighting-color", "color"}
BANNED = {"script": "a script", "foreignObject": "a foreignObject", "image": "an image", "style": "its own style block"}
CHAR, LINE, EDGE, FIRST = 9.6, 24, 18, 30  # claim: width per character at 18px, line height, left edge, first baseline
NAME = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
ROW = re.compile(r"^\| (.+?) \| \[([a-z0-9-]+)\]\(examples/\2/README\.md\) \|$", re.M)
DRAWING = re.compile(r'<g class="drawing" data-box="([^"]*)"(?: transform="[^"]*")?>\n?')
WRAP = '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">'


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raise ValueError("is not UTF-8 text") from None


def look(repo: Path) -> tuple[list[str], dict[str, str], list[str]]:
    """The shared look: its style rules, its definitions by id, and anything wrong with the file."""
    wrong, rules, defs = [], [], {}
    try:
        text = read(repo / LOOK)
        tree.fromstring(text)
    except (OSError, ValueError, tree.ParseError) as problem:
        return [], {}, [f"{LOOK} cannot be read as an SVG file ({problem})"]
    style = re.search(r"<style[^>]*>(.*?)</style>", text, re.S)
    block = re.search(r"<defs[^>]*>(.*?)</defs>", text, re.S)
    for line in (style.group(1) if style else "").splitlines():
        line = line.strip()
        if not line or line.startswith("<!--"):
            continue
        if re.fullmatch(r"[^{}]+\{[^{}]*\}", line):
            rules.append(line)
        else:
            wrong.append(f"{LOOK} holds a style rule that is not complete on one line: {line[:60]}")
    for line in (block.group(1) if block else "").splitlines():
        line = line.strip()
        if not line or line.startswith("<!--"):
            continue
        name = re.search(r'\bid="([\w.-]+)"', line)
        if name and line.endswith(">"):
            defs[name.group(1)] = line
        else:
            wrong.append(f"{LOOK} holds a definition that is not complete on one line with an id: {line[:60]}")
    for value in sorted({value.lower() for value in re.findall(r"#[0-9a-fA-F]{3,6}\b", "\n".join(rules + list(defs.values())))}):
        if value not in PALETTE:
            wrong.append(f"{LOOK} uses the colour {value}, which is not in PALETTE in tools/visuals.py")
    if not rules:
        wrong.append(f"{LOOK} holds no style rules")
    return rules, defs, wrong


def scan(body: str) -> dict:
    """What a drawing uses, read from its elements and attributes, never from its visible text."""
    try:
        root = tree.fromstring(f"{WRAP}{body}</svg>")
    except tree.ParseError as problem:
        raise ValueError(f"has a drawing that is not well-formed XML ({problem})") from None
    found = {"classes": set(), "ids": [], "refs": set(), "outside": set(), "elements": set(), "colours": set(), "sizes": set()}

    def paint(value: str) -> None:
        value = value.strip()
        inner = re.fullmatch(r"var\(\s*--[\w-]+\s*(?:,(.*))?\)", value, re.S)
        if inner:
            value = (inner.group(1) or "none").strip()
        target = re.match(r"url\(\s*['\"]?([^'\")\s]+)", value)
        if target:
            (found["refs"] if target.group(1).startswith("#") else found["outside"]).add(target.group(1).lstrip("#"))
        elif value:
            found["colours"].add(value.lower())

    for element in root.iter():
        if element is root:
            continue
        found["elements"].add(element.tag.split("}")[-1])
        for key, value in element.attrib.items():
            key = key.split("}")[-1]
            if key == "class":
                found["classes"].update(value.split())
            elif key == "id":
                found["ids"].append(value)
            elif key == "href":
                (found["refs"] if value.startswith("#") else found["outside"]).add(value.lstrip("#"))
            elif key in PAINTS:
                paint(value)
            elif key == "font-size":
                found["sizes"].add(value)
            elif key == "style":
                for part in value.split(";"):
                    name, _, setting = part.partition(":")
                    name, setting = name.strip(), setting.strip()
                    if name in PAINTS or (name.startswith("--") and re.match(r"#|[a-zA-Z]", setting)):
                        paint(setting)
                    elif name == "font-size":
                        found["sizes"].add(setting)
            elif "url(" in value:
                paint(value)
    return found


def parse(text: str, defs: dict[str, str] | None = None) -> dict:
    """Read the three authored parts of a figure. Raises ValueError naming what is wrong."""
    shape = '; write it as <g class="drawing" data-box="x y width height">, last in the file'
    group = DRAWING.search(text)
    if not group:
        loose = re.search(r'<g\b[^>]*\bclass=["\']drawing["\']', text)
        raise ValueError(("has a drawing group with other attributes" if loose else "has no drawing group") + shape)
    end = text.rfind("</g>")
    if end < group.end() or text[end + 4:].strip() != "</svg>":
        raise ValueError("holds markup after the drawing group; move it inside the group")
    before = text[: group.start()]
    root = re.match(r"\s*<svg\b[^>]*>", before)
    if not root:
        raise ValueError("does not start with an <svg> element")
    about = re.search(r'\baria-label="([^"]*)"', root.group(0))
    claim = re.search(r"<title>(.*?)</title>", before, re.S)
    if not claim or not claim.group(1).strip():
        raise ValueError("has no claim in a <title> before the drawing group")
    if not about or not about.group(1).strip():
        raise ValueError("has no description in the root aria-label")
    rest = before[root.end():].replace(claim.group(0), "", 1)
    rest = re.sub(r"<style>.*?</style>", "", rest, count=1, flags=re.S)
    for stamped in re.findall(r"<defs>.*?</defs>", rest, re.S):
        own = [name for name in re.findall(r'\bid="([\w.-]+)"', stamped) if defs is not None and name not in defs]
        if own:
            raise ValueError(f"defines #{own[0]} outside the drawing group; move its <defs> inside the group")
        rest = rest.replace(stamped, "", 1)
    rest = re.sub(r'<rect width="[\d.]+" height="[\d.]+" fill="#fff"/>', "", rest, count=1)
    rest = re.sub(r'<text class="claim"[^>]*>[^<]*</text>', "", rest)
    if rest.strip():
        raise ValueError(f"holds markup outside the drawing group ({rest.strip()[:40]}); move it inside the group")
    try:
        box = [float(f"{float(part):g}") for part in group.group(1).split()]
    except ValueError:
        box = []
    if len(box) != 4 or not all(math.isfinite(value) for value in box) or box[2] <= 0 or box[3] <= 0:
        raise ValueError(f'has data-box="{group.group(1)}"; it needs four numbers: x y width height')
    return {"claim": " ".join(claim.group(1).split()), "about": about.group(1), "box": box, "body": text[group.end():end].strip("\n")}


def wrap(claim: str, width: float) -> list[str]:
    """Break a claim into lines no wider than `width`, two balanced lines when one will not do."""
    def fits(line: str) -> bool:
        return len(line) * CHAR <= width

    words = claim.split()
    if fits(claim) or len(words) < 2:
        return [claim]
    pairs = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
    pairs = [pair for pair in pairs if fits(pair[0]) and fits(pair[1])]
    if pairs:
        return list(min(pairs, key=lambda pair: abs(len(pair[0]) - len(pair[1]))))
    lines = [words[0]]
    for word in words[1:]:
        if fits(f"{lines[-1]} {word}"):
            lines[-1] += f" {word}"
        else:
            lines.append(word)
    return lines


def render(figure: dict, rules: list[str], defs: dict[str, str]) -> str:
    """The whole file for a figure: its authored parts plus everything stamped from the look."""
    body, (x, y, width, height) = figure["body"], figure["box"]
    uses = scan(body)
    used = [line for name, line in defs.items() if name in uses["refs"] - set(uses["ids"])]
    known = uses["classes"] | {name for line in used for value in re.findall(r'\bclass="([^"]*)"', line) for name in value.split()} | {"claim"}
    kept = [rule for rule in rules if any(set(re.findall(r"\.([\w-]+)", part)) <= known for part in rule[: rule.index("{")].split(","))]
    canvas = math.ceil(max(width, 560)) + 8
    spare = canvas - width
    if spare > 120:
        left = EDGE - 14  # a narrow drawing starts under the heading; its box already holds a 14-unit margin
    else:
        canvas += spare % 2 == 1  # an even margin keeps a centred drawing on whole pixels
        left = (canvas - width) / 2
    lines = wrap(html.unescape(figure["claim"]), canvas - 2 * EDGE)
    top = FIRST + LINE * (len(lines) - 1) + 12
    tall = math.ceil(top + height + 4)
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {canvas} {tall}" width="{canvas}" height="{tall}" role="img" aria-label="{figure["about"]}">',
        f"<title>{figure['claim']}</title>", "<style>", *kept, "</style>",
    ]
    if used:
        out += ["<defs>", *used, "</defs>"]
    out.append(f'<rect width="{canvas}" height="{tall}" fill="#fff"/>')
    out += [f'<text class="claim" x="{EDGE}" y="{FIRST + LINE * i}">{html.escape(line, quote=False)}</text>' for i, line in enumerate(lines)]
    box = " ".join(f"{value:g}" for value in figure["box"])
    out += [f'<g class="drawing" data-box="{box}" transform="translate({left - x:g} {top - y:g})">', body, "</g>", "</svg>", ""]
    return "\n".join(out)


def categories(repo: Path) -> list[tuple[str, str]]:
    """(name, what its figures show) for each row of the table in SKILL.md, in table order."""
    return [(name, shows) for shows, name in ROW.findall(read(repo / SKILL / "SKILL.md"))]


def figures(repo: Path, category: str) -> list[Path]:
    return sorted(path for path in (repo / SKILL / "examples" / category).glob("*.svg") if path.is_file())


def claim_of(path: Path) -> str:
    try:
        found = re.search(r"<title>(.*?)</title>", read(path), re.S)
    except ValueError:
        found = None
    return html.unescape(" ".join(found.group(1).split())) if found else "(no claim)"


def listing(repo: Path, category: str, shows: str) -> str:
    rows = []
    for path in figures(repo, category):
        size = path.stat().st_size
        rows.append(f"- [{path.name}]({path.name}): {claim_of(path)}" + (f" (a long file, {round(size / 1000)} kB)" if size > 8000 else ""))
    return f"# {category.replace('-', ' ').capitalize()}\n\nEach figure shows {shows}.\n\n" + "\n".join(rows) + "\n"


def gallery(repo: Path) -> str:
    groups, total = [], 0
    for category, shows in categories(repo):
        cards = []
        for path in figures(repo, category):
            size = re.search(r'<svg\b[^>]*\bwidth="(\d+)" height="(\d+)"', path.read_text(encoding="utf-8", errors="replace"))
            w, h = size.groups() if size else ("568", "300")
            cards.append(f'<a href="{category}/{path.name}"><img src="{category}/{path.name}" width="{w}" height="{h}" loading="lazy" alt="{html.escape(claim_of(path))}"></a>')
        total += len(cards)
        groups.append(f'<h2 id="{category}">{html.escape(shows[0].upper() + shows[1:])} <code>{category}</code></h2>\n<div class="grid">\n' + "\n".join(cards) + "\n</div>")
    style = (
        ":root{color-scheme:light}*{box-sizing:border-box}body{margin:0;background:#f5f6f8;color:#1b1d21;font:16px/1.45 system-ui,-apple-system,\"Segoe UI\",Roboto,sans-serif}"
        "main{max-width:1280px;margin:0 auto;padding:40px 16px 72px}h1{font-size:2rem;letter-spacing:-0.025em;margin:0 0 4px}p{margin:0;color:#626976}"
        "h2{font-size:1.05rem;margin:40px 0 12px}h2 code{font:500 .8rem ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;color:#626976;margin-left:8px}"
        ".grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,400px),1fr));gap:14px;align-items:start}"
        ".grid a{display:block;background:#fff;border:1px solid #e3e6ea;border-radius:12px;overflow:hidden}.grid img{display:block;width:100%;height:auto}"
    )
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>Example figures</title>\n<style>{style}</style>\n</head>\n<body>\n<main>\n<h1>Example figures</h1>\n"
        f"<p>{total} figures in {len(groups)} groups, by what the picture shows. Numbers are illustrative.</p>\n" + "\n".join(groups) + "\n</main>\n</body>\n</html>\n"
    )


def generated(repo: Path) -> dict[Path, str]:
    """Every generated file and what it should hold."""
    examples = repo / SKILL / "examples"
    out = {examples / name / "README.md": listing(repo, name, shows) for name, shows in categories(repo) if (examples / name).is_dir()}
    out[examples / "index.html"] = gallery(repo)
    return out


def build(repo: Path = REPO) -> int:
    rules, defs, wrong = look(repo)
    if wrong:
        print("\n".join(wrong))
        return 1
    changed = 0
    for category, _ in categories(repo):
        for path in figures(repo, category):
            try:
                text = read(path)
                fresh = render(parse(text, defs), rules, defs)
            except ValueError as problem:
                print(f"{path.relative_to(repo).as_posix()} {problem}")
                return 1
            if fresh != text:
                path.write_text(fresh, encoding="utf-8")
                changed += 1
    for path, text in generated(repo).items():
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            path.write_text(text, encoding="utf-8")
            changed += 1
    print(f"{changed} files written" if changed else "everything was already in step")
    return 0


def blend(colour: str) -> bool:
    """True when a colour lies between two palette colours, as the steps of a ramp do."""
    def rgb(value: str) -> tuple[int, ...]:
        value = value.lstrip("#")
        value = "".join(ch * 2 for ch in value) if len(value) == 3 else value
        return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))

    target, palette = rgb(colour), [rgb(value) for value in sorted(PALETTE)]
    for a in palette:
        for b in palette:
            span = sum((q - p) ** 2 for p, q in zip(a, b))
            if not span:
                continue
            t = min(1.0, max(0.0, sum((c - p) * (q - p) for c, p, q in zip(target, a, b)) / span))
            if all(abs(c - (p + t * (q - p))) <= 3 for c, p, q in zip(target, a, b)):
                return True
    return False


def faults(text: str, rules: list[str], defs: dict[str, str]) -> list[str]:
    """What is wrong inside one figure file."""
    try:
        whole = tree.fromstring(text)
    except tree.ParseError as problem:
        return [f"is not well-formed XML ({problem})"]
    try:
        figure = parse(text, defs)
        uses = scan(figure["body"])
        fresh = render(figure, rules, defs)
    except ValueError as problem:
        return [str(problem)]
    found = []
    if fresh != text:
        found.append("is out of step with its claim, its box, or the shared look; run `just visuals`")
    claim = html.unescape(figure["claim"])
    if claim.endswith("."):
        found.append("has a claim that ends in a full stop")
    if len(claim.split()) > 16:
        found.append(f"has a claim of {len(claim.split())} words; keep it to about 12")
    for name in sorted(uses["elements"] & set(BANNED)):
        found.append(f"holds {BANNED[name]}; a figure stands alone and takes its look from {LOOK}")
    for target in sorted(uses["outside"]):
        found.append(f'refers to "{target}", outside the file')
    ids = [element.get("id") for element in whole.iter() if element.get("id")]
    for name in sorted({name for name in ids if ids.count(name) > 1}):
        found.append(f"defines #{name} more than once; an id in the drawing must not repeat one from {LOOK}")
    for name in sorted(uses["refs"] - set(ids)):
        found.append(f"refers to #{name}, which is neither in the file nor in {LOOK}")
    ruled = {name for rule in rules for name in re.findall(r"\.([\w-]+)", rule[: rule.index("{")])}
    for name in sorted(uses["classes"] - ruled):
        found.append(f'uses class "{name}", which has no rule in {LOOK}')
    for value in sorted(uses["colours"]):
        if value in KEYWORDS:
            continue
        if not re.fullmatch(r"#[0-9a-f]{3}(?:[0-9a-f]{3})?", value):
            found.append(f'uses the colour "{value}"; write a palette colour as a hex value')
        elif value not in PALETTE and not blend(value):
            found.append(f"uses the colour {value}, which is not in the palette or between two palette colours")
    for size in sorted(uses["sizes"]):
        number = re.match(r"\d+(?:\.\d+)?", size)
        if number and float(number.group(0)) < 12:
            found.append(f"sets text at {number.group(0)}px; keep text at 12px or more")
    return found


def check(repo: Path = REPO) -> list[str]:
    """Everything out of step in the library, each finding naming its file. Needs no browser."""
    skill = repo / SKILL
    rules, defs, found = look(repo)
    if not rules:
        return found
    named = categories(repo)
    examples = skill / "examples"
    for path in sorted(skill.rglob("*")):
        rel = path.relative_to(skill).as_posix()
        if path.is_dir() or rel in SHIPPED or path.name == ".DS_Store" or "__pycache__" in path.parts:
            continue
        parts = rel.split("/")
        if rel == "examples/index.html" or (len(parts) == 3 and parts[0] == "examples" and (parts[2] == "README.md" or parts[2].endswith(".svg"))):
            continue
        found.append(f"{SKILL}/{rel} does not belong in the skill; it ships the files named in SHIPPED in tools/visuals.py and examples/<category>/<form>.svg")
    on_disk = {path.name for path in examples.iterdir() if path.is_dir()} if examples.is_dir() else set()
    names = [name for name, _ in named]
    for name in sorted({name for name in names if names.count(name) > 1}):
        found.append(f"{SKILL}/SKILL.md has more than one row for {name}")
    for name in sorted(on_disk - set(names)):
        found.append(f"{SKILL}/examples/{name}/ has no row in the table in SKILL.md; add one that says what its figures show")
    for name in dict.fromkeys(names):
        if name not in on_disk:
            found.append(f"{SKILL}/SKILL.md has a row for {name}, but examples/{name}/ does not exist; remove the row or create the directory")
        elif not figures(repo, name):
            found.append(f"{SKILL}/examples/{name}/ holds no figure; remove the directory and its row in SKILL.md")
    for name in sorted(on_disk):
        if not NAME.fullmatch(name):
            found.append(f"{SKILL}/examples/{name}/ should be named in lower-case words joined by hyphens")
        for path in figures(repo, name):
            rel = path.relative_to(repo).as_posix()
            if not NAME.fullmatch(path.stem):
                found.append(f"{rel} should be named in lower-case words joined by hyphens")
            try:
                found += [f"{rel} {fault}" for fault in faults(read(path), rules, defs)]
            except ValueError as problem:
                found.append(f"{rel} {problem}")
    for path, text in generated(repo).items():
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            found.append(f"{path.relative_to(repo).as_posix()} is out of date; run `just visuals`")
    for path in [skill / "SKILL.md", *sorted((skill / "references").glob("*.md"))]:
        for link in re.findall(r"\]\(([^)#\s]+)\)", read(path)):
            if "://" not in link and not (path.parent / link).is_file():
                found.append(f"{path.relative_to(repo).as_posix()} links to {link}, which does not exist")
    return found


def browser_lint(repo: Path, targets: list[str]) -> int:
    """Run the skill's own check script on figures, in a local browser."""
    import importlib.util
    from concurrent.futures import ThreadPoolExecutor

    sys.dont_write_bytecode = True  # importing the shipped script must not leave a cache inside the skill
    spec = importlib.util.spec_from_file_location("check_figure", repo / SKILL / "scripts/check_figure.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    paths = [Path(target) for target in targets] or [path for name, _ in categories(repo) for path in figures(repo, name)]
    missing = [str(path) for path in paths if not path.is_file()]
    if missing:
        print("no such file: " + ", ".join(missing))
        return 2
    if not module.browser():
        print("no Chrome, Chromium or Edge found: nothing was checked")
        return 2
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda path: module.inspect(str(path)), paths))
    bad = 0
    for path, result in zip(paths, results):
        for finding in result["findings"]:
            bad += 1
            print(f"{path}: {finding}")
    print(f"{len(paths)} figures rendered, {bad} findings")
    return 1 if bad else 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["build"]:
        return build()
    if argv[:1] == ["check"]:
        found = check()
        print("\n".join(found) if found else "the example library is in step")
        return 1 if found else 0
    if argv[:1] == ["render"]:
        return browser_lint(REPO, argv[1:])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
