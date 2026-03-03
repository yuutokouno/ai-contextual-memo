from uuid import UUID

from app.domain.memo.entities.manual_edge import ManualEdge
from app.domain.memo.repositories.manual_edge_repository import IManualEdgeRepository


class InMemoryManualEdgeRepository(IManualEdgeRepository):
    """In-memory implementation of IManualEdgeRepository using a dict."""

    def __init__(self) -> None:
        self._storage: dict[tuple[str, str], ManualEdge] = {}

    def save(self, edge: ManualEdge) -> None:
        key = self._make_key(edge.source_id, edge.target_id)
        self._storage[key] = edge

    def delete(self, source_id: UUID, target_id: UUID) -> bool:
        key = self._make_key(source_id, target_id)
        if key in self._storage:
            del self._storage[key]
            return True
        return False

    def get_all(self) -> list[ManualEdge]:
        return list(self._storage.values())

    def exists(self, source_id: UUID, target_id: UUID) -> bool:
        return self._make_key(source_id, target_id) in self._storage

    @staticmethod
    def _make_key(source_id: UUID, target_id: UUID) -> tuple[str, str]:
        # Normalize key order so (a, b) == (b, a)
        ids = sorted([str(source_id), str(target_id)])
        return (ids[0], ids[1])
