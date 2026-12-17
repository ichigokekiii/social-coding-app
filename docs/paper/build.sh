#!/usr/bin/env bash
# Build the final paper: diagrams -> placeholders -> PDF (+ optional docx). Safe to re-run from any directory.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOCS="$(cd "$HERE/.." && pwd)"
PY="${PYTHON:-python3}"
cd "$HERE" || exit 1

# 1. Diagrams: render when the PNG is missing or older than the .mmd; keep the old PNG if rendering fails.
for mmd in "$HERE"/*.mmd; do
  [ -e "$mmd" ] || continue
  png="${mmd%.mmd}.png"
  if [ ! -f "$png" ] || [ "$mmd" -nt "$png" ]; then
    if ! "$PY" "$DOCS/render_mermaid.py" "$mmd" "$png"; then
      if [ -f "$png" ]; then echo "warning: could not render $(basename "$mmd"); keeping existing $(basename "$png")" >&2
      else echo "error: could not render $(basename "$mmd") and no PNG exists" >&2; exit 1; fi
    fi
  fi
done

# 2. Screenshots: make a labelled placeholder for each missing file (existing files are never touched).
mkdir -p "$HERE/screenshots"
while IFS='|' read -r file label; do
  "$PY" "$DOCS/make_placeholder.py" "$HERE/screenshots/$file" "$label" \
    || echo "warning: placeholder for $file failed" >&2
done <<'LIST'
pr-review.png|GitHub pull request review and squash merge
commit-history.png|Commit history on main
kanban.png|GitHub Projects Kanban board
jenkins-stage-view.png|Jenkins Stage View
webex-space.png|Webex space with build notifications
jenkins-failed-build.png|Failed Jenkins build
meet-team.png|Team on Google Meet
LIST

# 3. PDF (required) and docx (optional).
bash "$DOCS/build_pdf.sh" "$HERE/paper.md" "$HERE/Group 1_IT26210-Final-Documentation.pdf" "$HERE/paper.css" || exit 1
if ! pandoc "$HERE/paper.md" --resource-path="$HERE" -o "$HERE/Group 1_IT26210-Final-Documentation.docx"; then
  echo "warning: docx step failed; skipping" >&2
fi
echo "done"
