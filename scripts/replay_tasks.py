#!/usr/bin/env python3
"""Replay commit and test_run events with the correct task_id per commit.

`hk-capture.py replay-commits` applies one active task to every commit, which is
wrong for a multi-task repository. This maps each implementation commit to the
task it was registered under and re-sends its derived commit event.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

COMMIT_TO_TASK = {
    "72b9996": "task-c7db82263cbb",  # specs/handoff-create.md
    "20b5ce5": "task-98ceac8b0d32",  # specs/handoff-list.md
    "0e6eb29": "task-66d7fd55c91c",  # specs/handoff-export.md
    "f595e1b": "task-de0f915658bd",  # specs/handoff-ui.md
}


def load_capture():
    spec = importlib.util.spec_from_file_location("hk", ROOT / "capture" / "hk-capture.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def main() -> int:
    hk = load_capture()
    endpoint, token = hk._endpoint(), hk._token()
    if not token:
        print("capture is unconfigured", file=sys.stderr)
        return 1

    for short, task_id in COMMIT_TO_TASK.items():
        sha = hk._git_output(["rev-parse", short]).strip()
        if not sha:
            print(f"{short}: not found", file=sys.stderr)
            continue
        event = hk.commit_event_for_sha(
            sha,
            numstat=hk._git_output(["diff-tree", "--no-commit-id", "--numstat", "-r", sha]),
            message=hk._git_output(["log", "-1", "--format=%B", sha]),
            task_id=task_id,
        )
        status = hk._post(endpoint, hk.tools_call_body(event), token)
        print(
            f"{short} -> {task_id}  status={status}  "
            f"trailer={event.get('spec_trailer')}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
