# Registers

Override `:root` tokens from [page-template.html](../resources/page-template.html)
to match the reading register. Every register stays light-first (`color-scheme:
light`), keeps at least 90% neutral ground, and maintains ≥4.5:1 contrast for
body and muted text.

## `paper` (default)

Best for decision briefs, audits, architecture summaries, and recommendations.
Already baked into `page-template.html`. Swap `--accent` to `#b83a24`
(terracotta) when highlighting risk or deadline pressure instead of `#1d4f91`
(slate blue).

```css
:root {
  --bg: #f8f7f4;
  --surface: #ffffff;
  --surface-muted: #f1efe9;
  --ink: #14242b;
  --muted: #556066;
  --rule: #d2cfc7;
  --accent: #1d4f91;
}
```

## `academic`

Best for research memos, policy notes, and monochrome printable briefs where
the reader wants a calm paper-and-ink aesthetic with zero color distraction.

```css
:root {
  --bg: #ffffff;
  --surface: #ffffff;
  --surface-muted: #f6f6f4;
  --ink: #111111;
  --muted: #525252;
  --rule: #d4d4d4;
  --rule-strong: #111111;
  --accent: #111111;
  --accent-soft: #efefef;
  --font-sans: "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif;
}
```

## `compact`

Best for comparison matrices, schedules, inventories, and image contact sheets
where scannability across many items matters more than essay rhythm.

```css
:root {
  --bg: #fafafa;
  --surface: #ffffff;
  --surface-muted: #f2f2f0;
  --ink: #18181b;
  --muted: #52525b;
  --rule: #dcdce0;
  --accent: #1d4f91;
  --wide: 1120px;
}
body { font-size: 15px; line-height: 1.5; }
table { font-size: 0.875rem; }
thead th { position: sticky; top: 0; background: var(--surface); z-index: 1; }
```
