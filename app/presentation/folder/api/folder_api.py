from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from app.application.folder.folder_usecase import FolderTreeNode, FolderUsecase
from app.presentation.folder.schemas.folder_schemas import (
    CreateFolderRequest,
    FolderResponse,
    FolderTreeResponse,
    UpdateFolderRequest,
)

router = APIRouter(prefix="/folders", tags=["folders"])


def get_folder_usecase() -> FolderUsecase:
    from app.di.memo import container

    return container.folder_usecase


@router.post("", response_model=FolderResponse, status_code=201)
def create_folder(
    request: CreateFolderRequest,
    usecase: FolderUsecase = Depends(get_folder_usecase),
) -> FolderResponse:
    folder = usecase.create_folder(request.name, parent_id=request.parent_id)
    return FolderResponse(
        id=folder.id,
        name=folder.name,
        parent_id=folder.parent_id,
        created_at=folder.created_at,
    )


@router.get("", response_model=list[FolderResponse])
def get_folders(
    usecase: FolderUsecase = Depends(get_folder_usecase),
) -> list[FolderResponse]:
    folders = usecase.get_all_folders()
    return [
        FolderResponse(
            id=f.id,
            name=f.name,
            parent_id=f.parent_id,
            created_at=f.created_at,
        )
        for f in folders
    ]


@router.get("/tree", response_model=list[FolderTreeResponse])
def get_folder_tree(
    usecase: FolderUsecase = Depends(get_folder_usecase),
) -> list[FolderTreeResponse]:
    tree = usecase.get_folder_tree()
    return [_to_tree_response(node) for node in tree]


def _to_tree_response(node: FolderTreeNode) -> FolderTreeResponse:
    folder = node.folder
    return FolderTreeResponse(
        folder=FolderResponse(
            id=folder.id,
            name=folder.name,
            parent_id=folder.parent_id,
            created_at=folder.created_at,
        ),
        children=[_to_tree_response(c) for c in node.children],
    )


@router.patch("/{folder_id}", response_model=FolderResponse)
def rename_folder(
    folder_id: UUID,
    request: UpdateFolderRequest,
    usecase: FolderUsecase = Depends(get_folder_usecase),
) -> FolderResponse:
    folder = usecase.rename_folder(folder_id, request.name)
    if folder is None:
        raise HTTPException(status_code=404, detail="Folder not found")
    return FolderResponse(
        id=folder.id,
        name=folder.name,
        parent_id=folder.parent_id,
        created_at=folder.created_at,
    )


@router.delete("/{folder_id}", status_code=204)
def delete_folder(
    folder_id: UUID,
    usecase: FolderUsecase = Depends(get_folder_usecase),
) -> None:
    deleted = usecase.delete_folder(folder_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Folder not found")
