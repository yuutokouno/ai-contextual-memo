from uuid import UUID

from app.domain.folder.entities.folder import Folder
from app.domain.folder.repositories.folder_repository import IFolderRepository


class FolderTreeNode:
    """Folder with children for tree representation."""

    def __init__(
        self, folder: Folder, children: list["FolderTreeNode"] | None = None
    ) -> None:
        self.folder = folder
        self.children = children or []


class FolderUsecase:
    def __init__(self, repository: IFolderRepository) -> None:
        self._repository = repository

    def create_folder(self, name: str, parent_id: UUID | None = None) -> Folder:
        folder = Folder(name=name, parent_id=parent_id)
        self._repository.save(folder)
        return folder

    def get_all_folders(self) -> list[Folder]:
        return self._repository.get_all()

    def get_folder_tree(self) -> list[FolderTreeNode]:
        all_folders = self._repository.get_all()
        roots = [f for f in all_folders if f.parent_id is None]
        return [self._build_subtree(root, all_folders) for root in roots]

    def _build_subtree(
        self, folder: Folder, all_folders: list[Folder]
    ) -> FolderTreeNode:
        children = [f for f in all_folders if f.parent_id == folder.id]
        child_nodes = [self._build_subtree(c, all_folders) for c in children]
        return FolderTreeNode(folder=folder, children=child_nodes)

    def rename_folder(self, folder_id: UUID, name: str) -> Folder | None:
        folder = self._repository.get_by_id(folder_id)
        if folder is None:
            return None
        folder.name = name
        self._repository.save(folder)
        return folder

    def delete_folder(self, folder_id: UUID) -> bool:
        return self._repository.delete(folder_id)
