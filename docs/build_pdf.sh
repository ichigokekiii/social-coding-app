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
    nav = m.group(0).replace('<ul>', '<p class="toc-title"><strong>Table of Contents</strong></p><ul>', 1)
    h = h.replace(m.group(0), '')
    # first numbered/top-level heading after the title page starts page 3
    j = re.search(r'<h1 id=', h[h.index('class="title-page"'):])
    i = h.index('class="title-page"') + (j.start() if j else 0)
    h = h[:i] + nav + h[i:]
    open(f, "w", encoding="utf-8").write(h)
PY
print_pdf() {
  rm -f "$OUT"
  "$CHROME" --headless=new --disable-gpu --no-pdf-header-footer --print-to-pdf="$OUT" "file://$TMP/out.html" >/dev/null 2>&1 || true
}
print_pdf
# Second pass: read each TOC heading's real page from the first PDF, write the numbers into the TOC, print again.
if [ -s "$OUT" ]; then
python3 - "$TMP/out.html" "$OUT" <<'PY'
import re, sys, html
try:
    import pypdf
except ImportError:
    sys.exit(0)
f, pdf = sys.argv[1:3]
h = open(f, encoding="utf-8").read()
m = re.search(r'<nav id="TOC".*?</nav>', h, re.S)
if not m:
    sys.exit(0)
nav = m.group(0)
norm = lambda s: re.sub(r"\s+", " ", s).strip()
pages = [[norm(l) for l in (p.extract_text() or "").split("\n")] for p in pypdf.PdfReader(pdf).pages]
pat = re.compile(r'<li><a (href="[^"]*"[^>]*)>(.*?)</a>', re.S)
nums, start = [], 2  # page index 2 is the first page after the title page and the TOC
for mm in pat.finditer(nav):
    text = norm(html.unescape(re.sub(r"<[^>]+>", "", mm.group(2))))
    key = text[:40]
    found = ""
    for i in range(start, len(pages)):
        if any(l == text or (len(text) > 40 and l.startswith(key)) for l in pages[i]):
            found, start = str(i + 1), i
            break
    nums.append(found)
it = iter(nums)
def sub(mm):
    return ('<li><span class="toc-row"><a %s>%s</a><span class="dots"></span><span class="pg">%s</span></span>'
            % (mm.group(1), mm.group(2), next(it)))
h = h.replace(nav, pat.sub(sub, nav))
open(f, "w", encoding="utf-8").write(h)
PY
print_pdf
fi
[ -s "$OUT" ] || { echo "build_pdf: output missing or empty: $OUT" >&2; exit 1; }
echo "built $OUT"
