from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.memo.repositories.memo_repository import IMemoRepository
from app.domain.memo.services.ai_client import IAIClient
from app.domain.memo.services.embedding_client import IEmbeddingClient
from app.domain.memo.services.similarity import cosine_similarity

# Gap detection similarity thresholds
_GAP_SIMILARITY_MIN = 0.3
_GAP_SIMILARITY_MAX = 0.6


class GapSuggestion(BaseModel):
    """A pair of memos with detected knowledge gap and AI suggestions."""

    source_id: UUID
    target_id: UUID
    similarity: float
    suggestions: list[dict[str, str]] = Field(default_factory=list)


class GapDetectionUsecase:
    """Application service for detecting knowledge gaps between memos."""

    def __init__(
        self,
        repository: IMemoRepository,
        ai_client: IAIClient,
        embedding_client: IEmbeddingClient | None = None,
    ) -> None:
        self._repository = repository
        self._ai_client = ai_client
        self._embedding_client = embedding_client

    def detect_gap_for_pair(
        self, source_id: UUID, target_id: UUID
    ) -> GapSuggestion | None:
        """Detect knowledge gap between a specific pair of memos."""
        source = self._repository.get_by_id(source_id)
        target = self._repository.get_by_id(target_id)
        if source is None or target is None:
            return None
        if source.embedding is None or target.embedding is None:
            return None

        sim = cosine_similarity(source.embedding, target.embedding)
        suggestions = self._ai_client.suggest_gap_knowledge(
            source.content, target.content
        )
        return GapSuggestion(
            source_id=source_id,
            target_id=target_id,
            similarity=round(sim, 4),
            suggestions=suggestions,
        )

    def detect_gaps(self, max_pairs: int = 5) -> list[GapSuggestion]:
        """Detect knowledge gaps between memo pairs.

        Finds memo pairs with cosine similarity between 0.3 and 0.6
        (somewhat related but not strongly connected), then asks AI
        to suggest intermediate knowledge topics to bridge the gap.
        """
        memos = self._repository.get_all()
        memos_with_embedding = [m for m in memos if m.embedding is not None]

        if len(memos_with_embedding) < 2:
            return []

        # Find pairs within the gap similarity range
        gap_pairs: list[tuple[UUID, UUID, str, str, float]] = []
        for i, memo_a in enumerate(memos_with_embedding):
            for memo_b in memos_with_embedding[i + 1 :]:
                assert memo_a.embedding is not None  # noqa: S101
                assert memo_b.embedding is not None  # noqa: S101
                sim = cosine_similarity(memo_a.embedding, memo_b.embedding)
                if _GAP_SIMILARITY_MIN <= sim <= _GAP_SIMILARITY_MAX:
                    gap_pairs.append(
                        (memo_a.id, memo_b.id, memo_a.content, memo_b.content, sim)
                    )

        # Sort by similarity ascending (most distant first) and limit
        gap_pairs.sort(key=lambda x: x[4])
        gap_pairs = gap_pairs[:max_pairs]

        # For each pair, ask AI for gap-bridging suggestions
        results: list[GapSuggestion] = []
        for source_id, target_id, content_a, content_b, sim in gap_pairs:
            suggestions = self._ai_client.suggest_gap_knowledge(content_a, content_b)
            results.append(
                GapSuggestion(
                    source_id=source_id,
                    target_id=target_id,
                    similarity=round(sim, 4),
                    suggestions=suggestions,
                )
            )

        return results
