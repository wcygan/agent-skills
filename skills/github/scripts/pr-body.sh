#!/bin/sh
set -eu

usage() {
  echo 'Usage: pr-body.sh <body.md | PR number>'
  echo 'Check a local draft for home paths and email addresses.'
  echo 'A PR number reads the published body with gh and also checks image uploads.'
}

if [ "$#" -ne 1 ]; then
  usage >&2
  exit 2
fi
case "$1" in -h|--help) usage; exit 0 ;; esac

published=false
if [ -f "$1" ]; then
  body=$(cat < "$1")
else
  case "$1" in
    ''|*[!0-9]*) echo "Expected a local file or PR number, got $1" >&2; exit 2 ;;
  esac
  body=$(gh pr view "$1" --json body -q .body)
  published=true
fi

fail=0
say() { echo "  ✗ $1"; fail=1; }
description() { printf '%s\n' "$body"; }

description | grep -Eiq '(^|file://|[^[:alnum:]._/-])(/Users/|/home/|[A-Z]:[\\/]Users[\\/])' \
  && say 'a local path is in the text'
description | grep -Eio '[a-z0-9._%+-]+@([a-z0-9-]+\.)+[a-z]{2,}' \
  | grep -Eiv '^no-?reply@|@users\.noreply\.github\.com$' >/dev/null \
  && say 'an email address is in the text'

if "$published"; then
  markdown='!\[[^]]*\]\([[:space:]]*<?'
  html="<img[^>]*[[:space:]]src[[:space:]]*=[[:space:]]*[\"']?"
  upload='https://(github\.com/user-attachments|[a-z0-9.-]+\.githubusercontent\.com)/'
  description | grep -Eio "$markdown[^)]*\)|$html[^\"'[:space:]>]*" \
    | grep -Eiv "^($markdown|$html)$upload" >/dev/null \
    && say 'an image is not a GitHub upload (attach it with --attach)'
fi

if [ "$fail" -eq 0 ]; then
  echo "  ✓ description passes"
fi
exit "$fail"
