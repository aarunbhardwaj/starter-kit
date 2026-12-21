#!/bin/sh
# End-to-end smoke path used by DEPLOY.md. Requires a venv and the service on $BASE.
set -eu
BASE="${BASE:-http://127.0.0.1:8011}"

say() { printf '\n=== %s ===\n' "$1"; }

say "AC-HANDOFF-CREATE-1 valid payload returns 201 with an id"
curl -sS -X POST "$BASE/handoffs" -H 'Content-Type: application/json' \
  -d '{"author_id":"alex","severity":"warning","summary":"Deploy pending for the payments service"}' \
  -w '\nHTTP=%{http_code}\n'

say "AC-HANDOFF-CREATE-2 missing summary returns 400"
curl -sS -X POST "$BASE/handoffs" -H 'Content-Type: application/json' \
  -d '{"author_id":"alex","severity":"info"}' -w '\nHTTP=%{http_code}\n'

say "AC-HANDOFF-CREATE-3 invalid severity returns 400"
curl -sS -X POST "$BASE/handoffs" -H 'Content-Type: application/json' \
  -d '{"author_id":"alex","severity":"urgent","summary":"nope"}' -w '\nHTTP=%{http_code}\n'

say "seed two more rows"
curl -sS -X POST "$BASE/handoffs" -H 'Content-Type: application/json' \
  -d '{"author_id":"blair","severity":"critical","summary":"TLS certificate expires at midnight"}' \
  -o /dev/null -w 'HTTP=%{http_code}\n'
curl -sS -X POST "$BASE/handoffs" -H 'Content-Type: application/json' \
  -d '{"author_id":"casey","severity":"info","summary":"Rotated the staging database password"}' \
  -o /dev/null -w 'HTTP=%{http_code}\n'

say "AC-HANDOFF-LIST-1 default list, newest first"
curl -sS "$BASE/handoffs" -w '\nHTTP=%{http_code}\n'

say "AC-HANDOFF-LIST-2 severity=warning only"
curl -sS "$BASE/handoffs?severity=warning" -w '\nHTTP=%{http_code}\n'

say "AC-HANDOFF-LIST-3 malformed since returns 400"
curl -sS "$BASE/handoffs?since=not-a-timestamp" -w '\nHTTP=%{http_code}\n'

say "AC-HANDOFF-EXPORT-1 briefing with rows"
curl -sS "$BASE/handoffs/briefing?since=2026-12-21T00:00:00Z&until=2026-12-22T00:00:00Z" \
  -w '\nHTTP=%{http_code} CT=%{content_type}\n'

say "AC-HANDOFF-EXPORT-2 briefing with no rows"
curl -sS "$BASE/handoffs/briefing?since=2027-01-01T00:00:00Z&until=2027-01-02T00:00:00Z" \
  -w '\nHTTP=%{http_code} CT=%{content_type}\n'

say "AC-HANDOFF-UI-1 and AC-HANDOFF-UI-2 page renders rows"
curl -sS "$BASE/" -w '\nHTTP=%{http_code} CT=%{content_type}\n' \
  | grep -c 'data-testid="handoff-row"' || true
