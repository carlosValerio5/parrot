#!/usr/bin/env bash
# Launches Playwright's codegen tool against your portal's login page so you
# can click through the login + calendar flow and have Playwright print out
# the CSS selectors it recorded. Use those to fill in config/selectors.yaml.
set -euo pipefail

if [ -z "${1:-}" ]; then
  echo "Usage: $0 <portal-login-url>"
  exit 1
fi

playwright codegen "$1"
