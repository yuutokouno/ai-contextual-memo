from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.application.tag.tag_usecase import TagTreeNode, TagUsecase
from app.presentation.tag.schemas.tag_schemas import (
    CreateTagRequest,
    TagResponse,
    TagTreeResponse,
)

router = APIRouter(prefix="/tags", tags=["tags"])


def get_tag_usecase() -> TagUsecase:
    from app.di.memo import container

    return container.tag_usecase


@router.post("", response_model=TagResponse, status_code=201)
def create_tag(
    request: CreateTagRequest,
    usecase: TagUsecase = Depends(get_tag_usecase),
) -> TagResponse:
    tag = usecase.create_tag(request.name, parent_id=request.parent_id)
    return TagResponse(
        id=tag.id,
        name=tag.name,
        parent_id=tag.parent_id,
        created_at=tag.created_at,
    )


@router.get("", response_model=list[TagResponse])
def get_tags(
    usecase: TagUsecase = Depends(get_tag_usecase),
) -> list[TagResponse]:
    tags = usecase.get_all_tags()
    return [
        TagResponse(
            id=t.id,
            name=t.name,
            parent_id=t.parent_id,
            created_at=t.created_at,
        )
        for t in tags
    ]


@router.get("/tree", response_model=list[TagTreeResponse])
def get_tag_tree(
    usecase: TagUsecase = Depends(get_tag_usecase),
) -> list[TagTreeResponse]:
    tree = usecase.get_tag_tree()
    return [_to_tree_response(node) for node in tree]


def _to_tree_response(node: TagTreeNode) -> TagTreeResponse:
    tag = node.tag
    return TagTreeResponse(
        tag=TagResponse(
            id=tag.id,
            name=tag.name,
            parent_id=tag.parent_id,
            created_at=tag.created_at,
        ),
        children=[_to_tree_response(c) for c in node.children],
    )


@router.delete("/{tag_id}", status_code=204)
def delete_tag(
    tag_id: UUID,
    usecase: TagUsecase = Depends(get_tag_usecase),
) -> None:
    deleted = usecase.delete_tag(tag_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Tag not found")
