import pytest

from app.application.memo.gap_detection_usecase import GapDetectionUsecase
from app.domain.memo.entities.memo import Memo
from app.infrastructure.memo.db.repositories.in_memory_memo_repository import (
    InMemoryMemoRepository,
)
from tests.conftest import StubAIClient


@pytest.fixture
def repository() -> InMemoryMemoRepository:
    return InMemoryMemoRepository()


@pytest.fixture
def usecase(
    repository: InMemoryMemoRepository, stub_ai_client: StubAIClient
) -> GapDetectionUsecase:
    return GapDetectionUsecase(
        repository=repository, ai_client=stub_ai_client
    )


def _save_memo(
    repository: InMemoryMemoRepository,
    content: str,
    embedding: list[float] | None = None,
) -> Memo:
    """Helper: create and persist a memo with an optional embedding."""
    memo = Memo(content=content, embedding=embedding)
    repository.save(memo)
    return memo


# Controlled embeddings for deterministic cosine similarity:
#   vec_a <-> vec_b: cosine_similarity = 0.5  (within 0.3-0.6)
#   vec_a <-> vec_c: cosine_similarity ≈ 0.95 (too high, not a gap)
#   vec_b <-> vec_c: cosine_similarity ≈ 0.62 (slightly above 0.6)
_VEC_A = [1.0, 0.0, 0.0]
_VEC_B = [0.5, 0.866, 0.0]
_VEC_C = [0.95, 0.31, 0.0]


@pytest.mark.unit
class TestGapDetection:
    def test_類似度0_3_0_6のペアでギャップを検出する(
        self,
        usecase: GapDetectionUsecase,
        repository: InMemoryMemoRepository,
    ) -> None:
        memo_a = _save_memo(repository, "Python基礎", _VEC_A)
        memo_b = _save_memo(repository, "React入門", _VEC_B)

        results = usecase.detect_gaps()

        assert len(results) == 1
        result = results[0]
        assert result.source_id == memo_a.id
        assert result.target_id == memo_b.id
        assert 0.3 <= result.similarity <= 0.6
        assert len(result.suggestions) > 0
        assert result.suggestions[0]["title"] == "テスト中間知識"

    def test_メモが2件未満では空を返す(
        self,
        usecase: GapDetectionUsecase,
        repository: InMemoryMemoRepository,
    ) -> None:
        _save_memo(repository, "ひとつだけ", _VEC_A)

        results = usecase.detect_gaps()

        assert results == []

    def test_embeddingがないメモは除外される(
        self,
        usecase: GapDetectionUsecase,
        repository: InMemoryMemoRepository,
    ) -> None:
        # One memo with embedding, one without
        _save_memo(repository, "embeddingあり", _VEC_A)
        _save_memo(repository, "embeddingなし", embedding=None)

        results = usecase.detect_gaps()

        # Only 1 memo with embedding -> below minimum of 2
        assert results == []

    def test_max_pairsでペア数を制限できる(
        self,
        usecase: GapDetectionUsecase,
        repository: InMemoryMemoRepository,
    ) -> None:
        # Create 3 memos where multiple pairs fall in the gap range
        # vec_a <-> vec_b: 0.5 (in range)
        # vec_a <-> vec_d: ~0.43 (in range)
        # vec_b <-> vec_d: ~0.74 (out of range, too high)
        vec_d = [0.4, 0.6, 0.6]
        _save_memo(repository, "メモA", _VEC_A)
        _save_memo(repository, "メモB", _VEC_B)
        _save_memo(repository, "メモD", vec_d)

        # Without limit, should find 2 gap pairs
        all_gaps = usecase.detect_gaps(max_pairs=10)
        assert len(all_gaps) >= 2

        # With max_pairs=1, only 1 result
        limited = usecase.detect_gaps(max_pairs=1)
        assert len(limited) == 1

    def test_ギャップが無い場合は空リストを返す(
        self,
        usecase: GapDetectionUsecase,
        repository: InMemoryMemoRepository,
    ) -> None:
        # Two memos very similar (cosine similarity ≈ 0.95, above 0.6)
        _save_memo(repository, "メモA", _VEC_A)
        _save_memo(repository, "メモC", _VEC_C)

        results = usecase.detect_gaps()

        assert results == []


@pytest.mark.unit
class TestGapDetectionForPair:
    def test_指定ペアのギャップを検出する(
        self,
        usecase: GapDetectionUsecase,
        repository: InMemoryMemoRepository,
    ) -> None:
        memo_a = _save_memo(repository, "Python基礎", _VEC_A)
        memo_b = _save_memo(repository, "React入門", _VEC_B)

        result = usecase.detect_gap_for_pair(memo_a.id, memo_b.id)

        assert result is not None
        assert result.source_id == memo_a.id
        assert result.target_id == memo_b.id
        assert len(result.suggestions) > 0

    def test_存在しないメモIDではNoneを返す(
        self,
        usecase: GapDetectionUsecase,
        repository: InMemoryMemoRepository,
    ) -> None:
        from uuid import uuid4

        memo_a = _save_memo(repository, "メモA", _VEC_A)

        result = usecase.detect_gap_for_pair(memo_a.id, uuid4())

        assert result is None

    def test_embeddingなしメモではNoneを返す(
        self,
        usecase: GapDetectionUsecase,
        repository: InMemoryMemoRepository,
    ) -> None:
        memo_a = _save_memo(repository, "メモA", _VEC_A)
        memo_b = _save_memo(repository, "メモB", embedding=None)

        result = usecase.detect_gap_for_pair(memo_a.id, memo_b.id)

        assert result is None
