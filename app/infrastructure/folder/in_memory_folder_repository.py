from uuid import UUID

from app.domain.folder.entities.folder import Folder
from app.domain.folder.repositories.folder_repository import IFolderRepository


class InMemoryFolderRepository(IFolderRepository):
    """In-memory implementation of IFolderRepository using a dict."""

    def __init__(self) -> None:
        self._storage: dict[UUID, Folder] = {}

    def save(self, folder: Folder) -> None:
        self._storage[folder.id] = folder

    def get_all(self) -> list[Folder]:
        return list(self._storage.values())

    def get_by_id(self, folder_id: UUID) -> Folder | None:
        return self._storage.get(folder_id)

    def get_children(self, parent_id: UUID) -> list[Folder]:
        return [
            folder
            for folder in self._storage.values()
            if folder.parent_id == parent_id
        ]

    def delete(self, folder_id: UUID) -> bool:
        if folder_id in self._storage:
            del self._storage[folder_id]
            return True
        return False
