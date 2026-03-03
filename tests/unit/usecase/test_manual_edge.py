import math

import pytest

from app.application.memo.memo_usecase import MemoUsecase
from app.domain.memo.entities.memo import Memo
from app.infrastructure.memo.db.repositories.in_memory_manual_edge_repository import (
    InMemoryManualEdgeRepository,
)
from app.infrastructure.memo.db.repositories.in_memory_memo_repository import (
    InMemoryMemoRepository,
)
from tests.conftest import StubAIClient, StubEmbeddingClient


@pytest.fixture
def repository() -> InMemoryMemoRepository:
    return InMemoryMemoRepository()


@pytest.fixture
def manual_edge_repository() -> InMemoryManualEdgeRepository:
    return InMemoryManualEdgeRepository()


@pytest.fixture
def usecase(
    repository: InMemoryMemoRepository,
    stub_ai_client: StubAIClient,
    stub_embedding_client: StubEmbeddingClient,
    manual_edge_repository: InMemoryManualEdgeRepository,
) -> MemoUsecase:
    return MemoUsecase(
        repository=repository,
        ai_client=stub_ai_client,
        embedding_client=stub_embedding_client,
        manual_edge_repository=manual_edge_repository,
    )


def _unit_vector(angle_deg: float) -> list[float]:
    """Create a 3D unit vector at a given angle in the XY plane."""
    rad = math.radians(angle_deg)
    return [math.cos(rad), math.sin(rad), 0.0]


@pytest.mark.unit
class TestManualEdge:
    def test_手動エッジを作成できる(
        self,
        repository: InMemoryMemoRepository,
        usecase: MemoUsecase,
    ) -> None:
        memo_a = Memo(content="Python basics", embedding=_unit_vector(0))
        memo_b = Memo(content="Cooking recipes", embedding=_unit_vector(90))
        repository.save(memo_a)
        repository.save(memo_b)

        edge = usecase.add_manual_edge(memo_a.id, memo_b.id)

        assert edge.source_id == memo_a.id
        assert edge.target_id == memo_b.id
        assert edge.created_at is not None

    def test_手動エッジを削除できる(
        self,
        repository: InMemoryMemoRepository,
        usecase: MemoUsecase,
    ) -> None:
        memo_a = Memo(content="Python basics", embedding=_unit_vector(0))
        memo_b = Memo(content="Cooking recipes", embedding=_unit_vector(90))
        repository.save(memo_a)
        repository.save(memo_b)

        usecase.add_manual_edge(memo_a.id, memo_b.id)
        result = usecase.remove_manual_edge(memo_a.id, memo_b.id)

        assert result is True
        assert len(usecase.get_manual_edges()) == 0

    def test_存在しないエッジの削除はFalseを返す(
        self,
        repository: InMemoryMemoRepository,
        usecase: MemoUsecase,
    ) -> None:
        memo_a = Memo(content="Python basics", embedding=_unit_vector(0))
        memo_b = Memo(content="Cooking recipes", embedding=_unit_vector(90))
        repository.save(memo_a)
        repository.save(memo_b)

        result = usecase.remove_manual_edge(memo_a.id, memo_b.id)

        assert result is False

    def test_グラフに手動エッジが含まれる(
        self,
        repository: InMemoryMemoRepository,
        usecase: MemoUsecase,
    ) -> None:
        # memo_a and memo_b are far apart (90 degrees, cos~0.0)
        # so no computed edge at threshold=0.7
        memo_a = Memo(content="Python basics", embedding=_unit_vector(0))
        memo_b = Memo(content="Cooking recipes", embedding=_unit_vector(90))
        repository.save(memo_a)
        repository.save(memo_b)

        # Before manual edge: no edges
        graph_before = usecase.get_graph_data(threshold=0.7)
        assert len(graph_before.edges) == 0

        # Add manual edge
        usecase.add_manual_edge(memo_a.id, memo_b.id)

        # After manual edge: 1 edge with is_manual=True, similarity=1.0
        graph_after = usecase.get_graph_data(threshold=0.7)
        assert len(graph_after.edges) == 1
        edge = graph_after.edges[0]
        assert edge.is_manual is True
        assert edge.similarity == 1.0
        edge_pair = {edge.source, edge.target}
        assert edge_pair == {str(memo_a.id), str(memo_b.id)}

    def test_手動エッジと計算エッジが重複しない(
        self,
        repository: InMemoryMemoRepository,
        usecase: MemoUsecase,
    ) -> None:
        # memo_a and memo_c are close (10 degrees apart, cos~0.985)
        memo_a = Memo(content="Python basics", embedding=_unit_vector(0))
        memo_c = Memo(content="Python advanced", embedding=_unit_vector(10))
        repository.save(memo_a)
        repository.save(memo_c)

        # There should be 1 computed edge
        graph_before = usecase.get_graph_data(threshold=0.7)
        assert len(graph_before.edges) == 1

        # Add a manual edge for the same pair
        usecase.add_manual_edge(memo_a.id, memo_c.id)

        # Should still be 1 edge (not duplicated)
        graph_after = usecase.get_graph_data(threshold=0.7)
        assert len(graph_after.edges) == 1
        # The computed edge takes priority (is_manual=False)
        assert graph_after.edges[0].is_manual is False
