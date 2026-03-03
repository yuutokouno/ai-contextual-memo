from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.tag.entities.tag import Tag


class ITagRepository(ABC):
    """Interface for tag persistence operations."""

    @abstractmethod
    def save(self, tag: Tag) -> None: ...

    @abstractmethod
    def get_all(self) -> list[Tag]: ...

    @abstractmethod
    def get_by_id(self, tag_id: UUID) -> Tag | None: ...

    @abstractmethod
    def get_by_name(self, name: str) -> Tag | None: ...

    @abstractmethod
    def get_children(self, parent_id: UUID) -> list[Tag]: ...

    @abstractmethod
    def delete(self, tag_id: UUID) -> bool: ...
