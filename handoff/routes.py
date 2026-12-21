"""HTTP routes for the handoff service."""

import sqlite3
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request

from handoff.models import Handoff, HandoffCreate
from handoff.store import connect, init_db, insert_handoff

router = APIRouter()


def get_conn(request: Request):
    """Yield a per-request connection bound to the app's database path."""
    path: Path = request.app.state.db_path
    conn = connect(path)
    init_db(conn)
    try:
        yield conn
    finally:
        conn.close()


@router.get("/health")
def health() -> dict[str, str]:
    """Liveness probe used by DEPLOY.md smoke checks."""
    return {"status": "ok"}


@router.post("/handoffs", status_code=201)
def create_handoff(
    payload: HandoffCreate,
    conn: Annotated[sqlite3.Connection, Depends(get_conn)],
) -> Handoff:
    """Store a validated handoff (REQ-HANDOFF-CREATE-1, REQ-HANDOFF-CREATE-2)."""
    return insert_handoff(conn, payload)
