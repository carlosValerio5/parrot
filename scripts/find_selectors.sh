#!/usr/bin/env bash
# Launches Playwright's codegen tool against your portal's login page so you
# can click through the login + calendar flow. Codegen shows the recorded
# code live in a separate "Playwright Inspector" window (easy to miss if it
# opens behind your browser — Alt-Tab / Mission Control to find it), and
# also writes the final script to codegen_output.py once you close the
# browser. Use either to fill in config/selectors.yaml.
set -euo pipefail

if [ -z "${1:-}" ]; then
  echo "Usage: $0 <portal-login-url>"
  exit 1
fi

OUT_FILE="codegen_output.py"

echo "Recording to $OUT_FILE — a second 'Playwright Inspector' window should"
echo "also open showing the code live as you click. Close the browser when done."

playwright codegen --target python -o "$OUT_FILE" "$1"

echo
echo "Done. Recorded script:"
cat "$OUT_FILE"
