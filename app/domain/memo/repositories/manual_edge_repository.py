from abc import ABC, abstractmethod
from uuid import UUID

from app.domain.memo.entities.manual_edge import ManualEdge


class IManualEdgeRepository(ABC):
    """Interface for manual edge persistence operations."""

    @abstractmethod
    def save(self, edge: ManualEdge) -> None: ...

    @abstractmethod
    def delete(self, source_id: UUID, target_id: UUID) -> bool: ...

    @abstractmethod
    def get_all(self) -> list[ManualEdge]: ...

    @abstractmethod
    def exists(self, source_id: UUID, target_id: UUID) -> bool: ...
