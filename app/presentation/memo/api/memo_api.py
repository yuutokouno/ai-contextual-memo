from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from app.application.memo.edge_reason_usecase import EdgeReasonUsecase
from app.application.memo.gap_detection_usecase import GapDetectionUsecase
from app.application.memo.memo_usecase import GraphEdge as UsecaseGraphEdge
from app.application.memo.memo_usecase import MemoUsecase
from app.di.memo import container
from app.infrastructure.memo.external.pca_reducer import reduce_to_3d
from app.presentation.folder.api.folder_api import router as folder_router
from app.presentation.memo.schemas.memo_schemas import (
    CreateMemoRequest,
    CustomAxesRequest,
    EdgeReasonResponse,
    GapDetectionRequest,
    GapDetectionResponse,
    GapSuggestionItem,
    GapSuggestionResponse,
    Graph3DNodeResponse,
    Graph3DResponse,
    GraphEdgeResponse,
    GraphNodeResponse,
    GraphResponse,
    ManualEdgeRequest,
    ManualEdgeResponse,
    MemoResponse,
    Position3DResponse,
    SearchRequest,
    SearchResponse,
    UpdateMemoRequest,
)
from app.presentation.tag.api.tag_api import router as tag_router

app = FastAPI(
    title="AI-Contextual Memo (ACM)",
    description="AI-powered memo app with semantic search",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:1420",
        "http://127.0.0.1:1420",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tag_router)
app.include_router(folder_router)


def get_memo_usecase() -> MemoUsecase:
    return container.memo_usecase


def get_edge_reason_usecase() -> EdgeReasonUsecase:
    return container.edge_reason_usecase


def get_gap_detection_usecase() -> GapDetectionUsecase:
    return container.gap_detection_usecase


@app.post("/memos", response_model=MemoResponse, status_code=201)
def create_memo(
    request: CreateMemoRequest,
    usecase: MemoUsecase = Depends(get_memo_usecase),
) -> MemoResponse:
    memo = usecase.create_memo(request.content)
    return MemoResponse(
        id=memo.id,
        content=memo.content,
        summary=memo.summary,
        tags=memo.tags,
        folder_id=memo.folder_id,
        color=memo.color,
        created_at=memo.created_at,
    )


@app.get("/memos", response_model=list[MemoResponse])
def get_memos(
    usecase: MemoUsecase = Depends(get_memo_usecase),
) -> list[MemoResponse]:
    memos = usecase.get_all_memos()
    return [
        MemoResponse(
            id=m.id,
            content=m.content,
            summary=m.summary,
            tags=m.tags,
            folder_id=m.folder_id,
            color=m.color,
            created_at=m.created_at,
        )
        for m in memos
    ]


def _to_edge_response(
    e: UsecaseGraphEdge,
) -> GraphEdgeResponse:
    return GraphEdgeResponse(
        source=e.source,
        target=e.target,
        similarity=e.similarity,
        is_manual=e.is_manual,
    )


@app.get("/memos/graph", response_model=GraphResponse)
def get_graph(
    folder_id: str | None = Query(None),
    usecase: MemoUsecase = Depends(get_memo_usecase),
) -> GraphResponse:
    graph = usecase.get_graph_data(folder_id=folder_id)
    return GraphResponse(
        nodes=[
            GraphNodeResponse(
                id=n.id,
                label=n.label,
                content=n.content,
                tags=n.tags,
                color=n.color,
                created_at=n.created_at,
            )
            for n in graph.nodes
        ],
        edges=[_to_edge_response(e) for e in graph.edges],
    )


@app.get("/memos/graph/3d", response_model=Graph3DResponse)
def get_graph_3d(
    folder_id: str | None = Query(None),
    usecase: MemoUsecase = Depends(get_memo_usecase),
) -> Graph3DResponse:
    graph = usecase.get_graph_3d_data(reduce_fn=reduce_to_3d, folder_id=folder_id)
    return Graph3DResponse(
        nodes=[
            Graph3DNodeResponse(
                id=n.id,
                label=n.label,
                content=n.content,
                tags=n.tags,
                color=n.color,
                created_at=n.created_at,
                position=Position3DResponse(
                    x=n.position.x,
                    y=n.position.y,
                    z=n.position.z,
                ),
            )
            for n in graph.nodes
        ],
        edges=[_to_edge_response(e) for e in graph.edges],
    )


@app.post("/memos/graph/3d/custom-axes", response_model=Graph3DResponse)
def get_graph_3d_custom_axes(
    body: CustomAxesRequest,
    usecase: MemoUsecase = Depends(get_memo_usecase),
) -> Graph3DResponse:
    graph = usecase.get_graph_3d_custom_axes(
        x_axis=body.x_axis,
        y_axis=body.y_axis,
        z_axis=body.z_axis,
        folder_id=body.folder_id,
    )
    return Graph3DResponse(
        nodes=[
            Graph3DNodeResponse(
                id=n.id,
                label=n.label,
                content=n.content,
                tags=n.tags,
                color=n.color,
                created_at=n.created_at,
                position=Position3DResponse(
                    x=n.position.x,
                    y=n.position.y,
                    z=n.position.z,
                ),
            )
            for n in graph.nodes
        ],
        edges=[_to_edge_response(e) for e in graph.edges],
    )


@app.patch("/memos/{memo_id}", response_model=MemoResponse)
def update_memo(
    memo_id: UUID,
    request: UpdateMemoRequest,
    usecase: MemoUsecase = Depends(get_memo_usecase),
) -> MemoResponse:
    kwargs: dict[str, UUID | str | list[str] | None] = {}
    if request.content is not None:
        kwargs["content"] = request.content
    if "folder_id" in request.model_fields_set:
        kwargs["folder_id"] = request.folder_id
    if request.tags is not None:
        kwargs["tags"] = request.tags
    if "color" in request.model_fields_set:
        kwargs["color"] = request.color
    memo = usecase.update_memo(memo_id, **kwargs)  # type: ignore[arg-type]
    if memo is None:
        raise HTTPException(status_code=404, detail="Memo not found")
    return MemoResponse(
        id=memo.id,
        content=memo.content,
        summary=memo.summary,
        tags=memo.tags,
        folder_id=memo.folder_id,
        color=memo.color,
        created_at=memo.created_at,
    )


@app.post("/memos/{memo_id}/analyze", response_model=MemoResponse)
def analyze_memo(
    memo_id: UUID,
    usecase: MemoUsecase = Depends(get_memo_usecase),
) -> MemoResponse:
    memo = usecase.analyze_memo(memo_id)
    if memo is None:
        raise HTTPException(status_code=404, detail="Memo not found")
    return MemoResponse(
        id=memo.id,
        content=memo.content,
        summary=memo.summary,
        tags=memo.tags,
        folder_id=memo.folder_id,
        color=memo.color,
        created_at=memo.created_at,
    )


@app.delete("/memos/{memo_id}", status_code=204)
def delete_memo(
    memo_id: UUID,
    usecase: MemoUsecase = Depends(get_memo_usecase),
) -> None:
    deleted = usecase.delete_memo(memo_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Memo not found")


@app.post("/memos/search", response_model=SearchResponse)
def search_memos(
    request: SearchRequest,
    usecase: MemoUsecase = Depends(get_memo_usecase),
) -> SearchResponse:
    result = usecase.search_memos(request.query)
    return SearchResponse(
        answer=result.answer,
        related_memo_ids=result.related_memo_ids,
    )


@app.get(
    "/memos/edges/{source_id}/{target_id}/reason",
    response_model=EdgeReasonResponse,
)
def get_edge_reason(
    source_id: UUID,
    target_id: UUID,
    usecase: EdgeReasonUsecase = Depends(get_edge_reason_usecase),
) -> EdgeReasonResponse:
    reason = usecase.get_edge_reason(source_id, target_id)
    if reason is None:
        raise HTTPException(status_code=404, detail="Memo not found")
    return EdgeReasonResponse(
        source_id=source_id, target_id=target_id, reason=reason
    )


@app.post("/memos/edges/manual", response_model=ManualEdgeResponse, status_code=201)
def add_manual_edge(
    request: ManualEdgeRequest,
    usecase: MemoUsecase = Depends(get_memo_usecase),
) -> ManualEdgeResponse:
    edge = usecase.add_manual_edge(request.source_id, request.target_id)
    return ManualEdgeResponse(
        source_id=edge.source_id,
        target_id=edge.target_id,
        created_at=edge.created_at,
    )


@app.delete("/memos/edges/manual", status_code=204)
def remove_manual_edge(
    request: ManualEdgeRequest,
    usecase: MemoUsecase = Depends(get_memo_usecase),
) -> None:
    deleted = usecase.remove_manual_edge(request.source_id, request.target_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Manual edge not found")


@app.post("/memos/graph/gaps", response_model=GapDetectionResponse)
def detect_gaps(
    body: GapDetectionRequest,
    usecase: GapDetectionUsecase = Depends(get_gap_detection_usecase),
) -> GapDetectionResponse:
    gap = usecase.detect_gap_for_pair(body.source_id, body.target_id)
    if gap is None:
        return GapDetectionResponse(gaps=[])
    return GapDetectionResponse(
        gaps=[
            GapSuggestionResponse(
                source_id=gap.source_id,
                target_id=gap.target_id,
                similarity=gap.similarity,
                suggestions=[
                    GapSuggestionItem(
                        title=s["title"],
                        description=s["description"],
                    )
                    for s in gap.suggestions
                ],
            )
        ]
    )
