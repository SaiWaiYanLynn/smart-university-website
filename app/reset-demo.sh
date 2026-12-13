#!/usr/bin/env bash
# Puts the sample data and the demo clock of a live server back to the start (Tuesday 15 December 2026, 09:00).
# LINE and Telegram stay linked. Use it before a demonstration.
#
# It needs two values in your secrets file, which is ~/Desktop/thales-secrets.env unless you set THALES_SECRETS:
#   THALES_URL=https://the-address-of-your-app
#   THALES_RESET_KEY=the same secret as THALES_RESET_KEY in the settings of the app on the server
# The key is never printed.
set -euo pipefail
FILE="${THALES_SECRETS:-$HOME/Desktop/thales-secrets.env}"
value() { grep -E "^$1=" "$FILE" 2>/dev/null | head -1 | cut -d= -f2- | tr -d '\r' || true; }
URL="${1:-$(value THALES_URL)}"
KEY="$(value THALES_RESET_KEY)"
if [ -z "$URL" ] || [ -z "$KEY" ]; then
  echo "Missing THALES_URL or THALES_RESET_KEY in $FILE" >&2
  exit 1
fi
code=$(curl -s -o /dev/null -w '%{http_code}' -X POST -H @<(printf 'X-Reset-Key: %s\n' "$KEY") "${URL%/}/api/demo/reset")
if [ "$code" = "200" ]; then
  echo "Done. The sample data and the demo clock are back at the start."
else
  echo "The server answered $code. Check the address and that THALES_RESET_KEY is set on the server too." >&2
  exit 1
fi
