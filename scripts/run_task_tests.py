#!/usr/bin/env python3
"""Run each task's test file through the capture harness so a test_run is recorded per task.

`hk-capture.py test -- <cmd>` attaches the active task from
`.hk-capture/active_task.json`. This sets that file per task, runs the matching
test file, and leaves the last task active.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAPTURE_DIR = ROOT / ".hk-capture"

TASKS = [
    ("task-c7db82263cbb", "specs/handoff-create.md", "tests/test_create.py"),
    ("task-98ceac8b0d32", "specs/handoff-list.md", "tests/test_list.py"),
    ("task-66d7fd55c91c", "specs/handoff-export.md", "tests/test_export.py"),
    ("task-de0f915658bd", "specs/handoff-ui.md", "tests/test_ui.py"),
]


def main() -> int:
    failed = 0
    for task_id, spec_path, test_file in TASKS:
        CAPTURE_DIR.mkdir(parents=True, exist_ok=True)
        (CAPTURE_DIR / "active_task.json").write_text(
            json.dumps({"task_id": task_id, "spec_trailer": spec_path}),
            encoding="utf-8",
        )
        completed = subprocess.run(
            [sys.executable, "capture/hk-capture.py", "test", "--",
             ".venv/bin/pytest", "-q", test_file],
            cwd=ROOT,
            check=False,
        )
        status = "ok" if completed.returncode == 0 else "FAILED"
        print(f"{task_id}  {test_file}  {status}", file=sys.stderr)
        if completed.returncode != 0:
            failed += 1
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
