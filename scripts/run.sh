#!/bin/sh
# Start the Shift Handoff Log service on localhost.
set -eu
cd "$(dirname "$0")/.."
exec .venv/bin/uvicorn handoff.main:app --host 127.0.0.1 --port 8000 --reload
