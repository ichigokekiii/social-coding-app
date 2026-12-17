#!/usr/bin/env bash
# Usage: bash docs/build_pdf.sh <input.md> <output.pdf> [extra.css]
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
[ $# -ge 2 ] || { echo "usage: build_pdf.sh <input.md> <output.pdf> [extra.css]" >&2; exit 2; }
IN="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"
mkdir -p "$(dirname "$2")"
OUT="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
EXTRA="${3:-}"
CHROME="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
FM="$(awk 'NR==1&&/^---$/{f=1;next} f&&/^(---|\.\.\.)$/{exit} f' "$IN")"
TITLE="$(printf '%s\n' "$FM" | sed -n -E 's/^title:[[:space:]]*"?([^"]*)"?[[:space:]]*$/\1/p' | head -1)"
ARGS=(--standalone --embed-resources --resource-path="$(dirname "$IN")" --css "$HERE/print.css")
[ -n "$EXTRA" ] && ARGS+=(--css "$(cd "$(dirname "$EXTRA")" && pwd)/$(basename "$EXTRA")")
printf '%s\n' "$FM" | grep -Eq '^toc:[[:space:]]*true' && ARGS+=(--toc)
[ -n "$TITLE" ] && ARGS+=(--metadata "title=$TITLE")
pandoc "${ARGS[@]}" "$IN" -o "$TMP/out.html"
# pandoc emits the TOC first; move it to just after the title page (if any)
python3 - "$TMP/out.html" <<'PY'
import re, sys
f = sys.argv[1]; h = open(f, encoding="utf-8").read()
m = re.search(r'<nav id="TOC".*?</nav>', h, re.S)
t = re.search(r'class="title-page"', h)
if m and t and m.start() < t.start():
    nav = m.group(0).replace('<ul>', '<p><strong>Table of Contents</strong></p><ul>', 1)
    h = h.replace(m.group(0), '')
    # first numbered/top-level heading after the title page starts page 3
    j = re.search(r'<h1 id=', h[h.index('class="title-page"'):])
    i = h.index('class="title-page"') + (j.start() if j else 0)
    h = h[:i] + nav + h[i:]
    open(f, "w", encoding="utf-8").write(h)
PY
rm -f "$OUT"
"$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf="$OUT" "file://$TMP/out.html" >/dev/null 2>&1 || true
[ -s "$OUT" ] || { echo "build_pdf: output missing or empty: $OUT" >&2; exit 1; }
echo "built $OUT"
