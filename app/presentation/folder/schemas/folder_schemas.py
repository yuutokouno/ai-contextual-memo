from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class CreateFolderRequest(BaseModel):
    name: str
    parent_id: UUID | None = None


class FolderResponse(BaseModel):
    id: UUID
    name: str
    parent_id: UUID | None = None
    created_at: datetime


class UpdateFolderRequest(BaseModel):
    name: str


class FolderTreeResponse(BaseModel):
    folder: FolderResponse
    children: list["FolderTreeResponse"] = Field(default_factory=list)
