from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class ManualEdge(BaseModel):
    """Entity representing a user-created edge between two memos."""

    source_id: UUID
    target_id: UUID
    created_at: datetime = Field(default_factory=datetime.now)
