#!/bin/sh
# Check a pull request description before (a file) or after (a PR number) it is published.
# Usage: pr-body.sh <body.md | PR number>
set -eu
arg=${1:?usage: pr-body.sh <body.md | PR number>}
if [ -f "$arg" ]; then body=$(cat "$arg"); else body=$(gh pr view "$arg" --json body -q .body); fi

fail=0
say() { echo "  ✗ $1"; fail=1; }
has() { printf '%s\n' "$body" | grep -Eiq -- "$1"; }

has '(^|[^a-z])not run' || say 'no "Not run" list: name what was skipped and why (write "Not run: nothing" if so)'
has '^#+ *(check|test|verif)|(^|[^a-z])(checked|tested|verified)' || say 'nothing says what was checked: name the commands that were run'
has '/Users/|/home/[a-z]|[A-Z]:\\Users' && say 'a local path is in the text'
has '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.(com|io|net|org)' \
  && ! has 'noreply@' && say 'an email address is in the text'
printf '%s\n' "$body" | grep -Eo '!\[[^]]*\]\([^)]*\)|<img[^>]*src="[^"]*"' \
  | grep -Ev 'https://(github\.com/user-attachments|[a-z-]*\.githubusercontent\.com)/' >/dev/null \
  && [ ! -f "$arg" ] && say 'an image is not a GitHub upload (attach it with --attach)'

[ "$fail" -eq 0 ] && echo "  ✓ description passes" || exit 1
