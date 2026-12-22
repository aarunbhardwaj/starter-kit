"""Request and response shapes for handoff records."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

Severity = Literal["info", "warning", "critical"]


class HandoffCreate(BaseModel):
    """Payload accepted by POST /handoffs (REQ-HANDOFF-CREATE-2)."""

    author_id: str = Field(min_length=1, max_length=80)
    severity: Severity
    summary: str = Field(min_length=1, max_length=500)


class Handoff(BaseModel):
    """Stored handoff returned to clients (REQ-HANDOFF-CREATE-1)."""

    id: str
    author_id: str
    created_at: datetime
    severity: Severity
    summary: str
