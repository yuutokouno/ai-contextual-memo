from uuid import UUID

from app.domain.tag.entities.tag import Tag
from app.domain.tag.repositories.tag_repository import ITagRepository


class InMemoryTagRepository(ITagRepository):
    """In-memory implementation of ITagRepository using a dict."""

    def __init__(self) -> None:
        self._storage: dict[UUID, Tag] = {}

    def save(self, tag: Tag) -> None:
        self._storage[tag.id] = tag

    def get_all(self) -> list[Tag]:
        return list(self._storage.values())

    def get_by_id(self, tag_id: UUID) -> Tag | None:
        return self._storage.get(tag_id)

    def get_by_name(self, name: str) -> Tag | None:
        for tag in self._storage.values():
            if tag.name == name:
                return tag
        return None

    def get_children(self, parent_id: UUID) -> list[Tag]:
        return [
            tag
            for tag in self._storage.values()
            if tag.parent_id == parent_id
        ]

    def delete(self, tag_id: UUID) -> bool:
        if tag_id in self._storage:
            del self._storage[tag_id]
            return True
        return False
