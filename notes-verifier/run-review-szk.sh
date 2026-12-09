#!/bin/bash
# Opens the Sheet Reviewer on the S-ZK designs that passed the full-text assessment (8 December 2026): each design's evidence
# sheet against its PDF, with your verification recorded fact by fact in data-szk/sheet-review.json. The main review's sheets,
# list and review record are not touched.
#   notes-verifier/run-review-szk.sh
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
PY="$HERE/.venv/bin/python"
[ -x "$PY" ] || "$HERE/setup.sh" || exit 1
python3 "$ROOT/scripts/search_ppml/szk_sheets.py" reviewer || exit 1
cd "$HERE" && exec "$PY" "$HERE/sheet_reviewer.py" --data data-szk --sheets "$ROOT/search-ppml/evidence/szk-search/sheets" "$@"
