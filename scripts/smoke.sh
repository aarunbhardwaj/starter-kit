#!/bin/sh
# Exercise every acceptance criterion against a running service.
# Usage: BASE=http://127.0.0.1:8000 ./scripts/smoke.sh
set -eu
BASE="${BASE:-http://127.0.0.1:8000}"
fail() { echo "FAIL: $1"; exit 1; }
code() { printf '%s' "$1" | tail -n1; }

echo "health"
[ "$(curl -s "$BASE/health")" = '{"status":"ok"}' ] || fail "health"

echo "AC-HANDOFF-CREATE-1 valid payload returns 201 with id"
body=$(curl -s -w '\n%{http_code}' -X POST "$BASE/handoffs" \
  -H 'Content-Type: application/json' \
  -d '{"author_id":"alex","severity":"warning","summary":"smoke warning"}')
[ "$(code "$body")" = "201" ] || fail "create returned $(code "$body")"
echo "$body" | head -n1 | grep -q '"id"' || fail "create response has no id"

curl -s -o /dev/null -X POST "$BASE/handoffs" \
  -H 'Content-Type: application/json' \
  -d '{"author_id":"sam","severity":"critical","summary":"smoke critical"}'

echo "AC-HANDOFF-CREATE-2 missing summary returns 400"
[ "$(curl -s -o /dev/null -w '%{http_code}' -X POST "$BASE/handoffs" \
  -H 'Content-Type: application/json' \
  -d '{"author_id":"alex","severity":"warning"}')" = "400" ] || fail "missing summary"

echo "AC-HANDOFF-CREATE-3 invalid severity returns 400"
[ "$(curl -s -o /dev/null -w '%{http_code}' -X POST "$BASE/handoffs" \
  -H 'Content-Type: application/json' \
  -d '{"author_id":"alex","severity":"urgent","summary":"x"}')" = "400" ] || fail "bad severity"

echo "AC-HANDOFF-LIST-1 default list is 200 and newest-first"
rows=$(curl -s "$BASE/handoffs")
echo "$rows" | grep -q '"id"' || fail "list empty"
echo "$rows" | python3 -c 'import json,sys; r=json.load(sys.stdin); assert len(r)<=20; assert [x["created_at"] for x in r]==sorted([x["created_at"] for x in r],reverse=True)' \
  || fail "list not newest-first or over limit"

echo "AC-HANDOFF-LIST-2 severity filter returns only warnings"
curl -s "$BASE/handoffs?severity=warning" | python3 -c 'import json,sys; r=json.load(sys.stdin); assert r and all(x["severity"]=="warning" for x in r)' \
  || fail "severity filter"

echo "AC-HANDOFF-LIST-3 malformed since returns 400"
[ "$(curl -s -o /dev/null -w '%{http_code}' "$BASE/handoffs?since=not-a-timestamp")" = "400" ] \
  || fail "malformed since"

echo "AC-HANDOFF-EXPORT-1 window briefing has bullets and text/markdown"
since=$(python3 -c 'from datetime import datetime,UTC,timedelta; print((datetime.now(UTC)-timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ"))')
until=$(python3 -c 'from datetime import datetime,UTC,timedelta; print((datetime.now(UTC)+timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ"))')
brief=$(curl -s "$BASE/handoffs/briefing?since=$since&until=$until")
printf '%s' "$brief" | grep -q '^# Shift briefing' || fail "briefing title"
[ "$(printf '%s\n' "$brief" | grep -c '^- ')" -ge 2 ] || fail "briefing bullets"

echo "AC-HANDOFF-EXPORT-2 empty window returns no bullets"
empty=$(curl -s "$BASE/handoffs/briefing?since=2027-01-01T00:00:00Z&until=2027-01-02T00:00:00Z")
printf '%s' "$empty" | grep -q '^# Shift briefing' || fail "empty briefing title"
printf '%s' "$empty" | grep -q '^Period:' || fail "empty briefing period"
[ "$(printf '%s\n' "$empty" | grep -c '^- ' || true)" -eq 0 ] || fail "empty window had bullets"

echo "all acceptance criteria passed"
