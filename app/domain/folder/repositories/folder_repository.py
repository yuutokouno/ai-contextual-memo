from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.folder.entities.folder import Folder


class IFolderRepository(ABC):
    """Interface for folder persistence operations."""

    @abstractmethod
    def save(self, folder: Folder) -> None: ...

    @abstractmethod
    def get_all(self) -> list[Folder]: ...

    @abstractmethod
    def get_by_id(self, folder_id: UUID) -> Folder | None: ...

    @abstractmethod
    def get_children(self, parent_id: UUID) -> list[Folder]: ...

    @abstractmethod
    def delete(self, folder_id: UUID) -> bool: ...
