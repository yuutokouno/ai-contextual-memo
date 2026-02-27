from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class CreateTagRequest(BaseModel):
    name: str
    parent_id: UUID | None = None


class TagResponse(BaseModel):
    id: UUID
    name: str
    parent_id: UUID | None = None
    created_at: datetime


class TagTreeResponse(BaseModel):
    tag: TagResponse
    children: list["TagTreeResponse"] = Field(default_factory=list)
