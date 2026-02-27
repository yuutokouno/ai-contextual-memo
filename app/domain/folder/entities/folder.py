from datetime import datetime
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class Folder(BaseModel):
    """Folder entity for organizing memos into a hierarchical structure."""

    id: UUID = Field(default_factory=uuid4)
    name: str
    parent_id: UUID | None = None
    created_at: datetime = Field(default_factory=datetime.now)
