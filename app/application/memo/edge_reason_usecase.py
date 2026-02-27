from uuid import UUID

from app.domain.memo.repositories.memo_repository import IMemoRepository
from app.domain.memo.services.ai_client import IAIClient


class EdgeReasonUsecase:
    """Application service for explaining edge connections between memos."""

    def __init__(
        self, repository: IMemoRepository, ai_client: IAIClient
    ) -> None:
        self._repository = repository
        self._ai_client = ai_client
        self._cache: dict[tuple[str, str], str] = {}

    def get_edge_reason(
        self, source_id: UUID, target_id: UUID
    ) -> str | None:
        """Return an AI-generated explanation of why two memos are connected.

        Uses a normalized cache key (sorted IDs) so that
        ``get_edge_reason(a, b)`` and ``get_edge_reason(b, a)``
        share the same cache entry.
        """
        cache_key: tuple[str, str] = tuple(  # type: ignore[assignment]
            sorted([str(source_id), str(target_id)])
        )
        if cache_key in self._cache:
            return self._cache[cache_key]

        memo_a = self._repository.get_by_id(source_id)
        memo_b = self._repository.get_by_id(target_id)
        if memo_a is None or memo_b is None:
            return None

        reason = self._ai_client.explain_connection(
            memo_a.content, memo_b.content
        )
        self._cache[cache_key] = reason
        return reason
