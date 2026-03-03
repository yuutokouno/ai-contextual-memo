from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class CreateMemoRequest(BaseModel):
    content: str


class MemoResponse(BaseModel):
    id: UUID
    content: str
    summary: str | None = None
    tags: list[str] = Field(default_factory=list)
    folder_id: UUID | None = None
    color: str | None = None
    created_at: datetime


class UpdateMemoRequest(BaseModel):
    content: str | None = None
    folder_id: UUID | None = None
    tags: list[str] | None = None
    color: str | None = None


class SearchRequest(BaseModel):
    query: str


class SearchResponse(BaseModel):
    answer: str
    related_memo_ids: list[str] = Field(default_factory=list)


class GraphNodeResponse(BaseModel):
    id: str
    label: str
    content: str
    tags: list[str] = Field(default_factory=list)
    color: str | None = None
    created_at: datetime


class GraphEdgeResponse(BaseModel):
    source: str
    target: str
    similarity: float
    is_manual: bool = False


class GraphResponse(BaseModel):
    nodes: list[GraphNodeResponse] = Field(default_factory=list)
    edges: list[GraphEdgeResponse] = Field(default_factory=list)


class Position3DResponse(BaseModel):
    x: float
    y: float
    z: float


class Graph3DNodeResponse(BaseModel):
    id: str
    label: str
    content: str
    tags: list[str] = Field(default_factory=list)
    color: str | None = None
    created_at: datetime
    position: Position3DResponse


class Graph3DResponse(BaseModel):
    nodes: list[Graph3DNodeResponse] = Field(default_factory=list)
    edges: list[GraphEdgeResponse] = Field(default_factory=list)


class CustomAxesRequest(BaseModel):
    x_axis: str
    y_axis: str
    z_axis: str
    folder_id: str | None = None


class EdgeReasonResponse(BaseModel):
    source_id: UUID
    target_id: UUID
    reason: str


class ManualEdgeRequest(BaseModel):
    source_id: UUID
    target_id: UUID


class ManualEdgeResponse(BaseModel):
    source_id: UUID
    target_id: UUID
    created_at: datetime


class GapDetectionRequest(BaseModel):
    source_id: UUID
    target_id: UUID


class GapSuggestionItem(BaseModel):
    title: str
    description: str


class GapSuggestionResponse(BaseModel):
    source_id: UUID
    target_id: UUID
    similarity: float
    suggestions: list[GapSuggestionItem]


class GapDetectionResponse(BaseModel):
    gaps: list[GapSuggestionResponse]
