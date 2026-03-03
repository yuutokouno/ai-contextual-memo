from uuid import uuid4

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


def _emb(base: list[float], dim: int = 384) -> list[float]:
    return (base * ((dim // len(base)) + 1))[:dim]


@pytest.fixture
def repository() -> InMemoryMemoRepository:
    return InMemoryMemoRepository()


@pytest.fixture
def manual_edge_repo() -> InMemoryManualEdgeRepository:
    return InMemoryManualEdgeRepository()


@pytest.fixture
def usecase(
    repository: InMemoryMemoRepository,
    stub_ai_client: StubAIClient,
    stub_embedding_client: StubEmbeddingClient,
    manual_edge_repo: InMemoryManualEdgeRepository,
) -> MemoUsecase:
    return MemoUsecase(
        repository=repository,
        ai_client=stub_ai_client,
        embedding_client=stub_embedding_client,
        manual_edge_repository=manual_edge_repo,
    )


def _reduce_stub(embeddings: list[list[float]]) -> list[dict[str, float]]:
    """Trivial PCA stub for testing."""
    return [{"x": 0.0, "y": 0.0, "z": 0.0} for _ in embeddings]


@pytest.mark.unit
class TestGraphFolderFilter:
    def test_2Dグラフをフォルダで絞り込める(
        self,
        repository: InMemoryMemoRepository,
        usecase: MemoUsecase,
    ) -> None:
        folder_a = uuid4()
        folder_b = uuid4()
        m1 = Memo(content="memo1", folder_id=folder_a, embedding=_emb([1.0, 0.0]))
        m2 = Memo(content="memo2", folder_id=folder_b, embedding=_emb([0.0, 1.0]))
        m3 = Memo(content="memo3", folder_id=folder_a, embedding=_emb([0.5, 0.5]))
        repository.save(m1)
        repository.save(m2)
        repository.save(m3)

        graph = usecase.get_graph_data(folder_id=str(folder_a))
        assert len(graph.nodes) == 2
        ids = {n.id for n in graph.nodes}
        assert str(m1.id) in ids
        assert str(m3.id) in ids

    def test_未分類フィルタでfolder_idなしのメモのみ返す(
        self,
        repository: InMemoryMemoRepository,
        usecase: MemoUsecase,
    ) -> None:
        folder_a = uuid4()
        m1 = Memo(content="categorized", folder_id=folder_a, embedding=_emb([1.0]))
        m2 = Memo(content="uncategorized", folder_id=None, embedding=_emb([0.5]))
        repository.save(m1)
        repository.save(m2)

        graph = usecase.get_graph_data(folder_id="__uncategorized__")
        assert len(graph.nodes) == 1
        assert graph.nodes[0].id == str(m2.id)

    def test_フィルタなしで全メモを返す(
        self,
        repository: InMemoryMemoRepository,
        usecase: MemoUsecase,
    ) -> None:
        folder_a = uuid4()
        m1 = Memo(content="m1", folder_id=folder_a, embedding=_emb([1.0]))
        m2 = Memo(content="m2", folder_id=None, embedding=_emb([0.5]))
        repository.save(m1)
        repository.save(m2)

        graph = usecase.get_graph_data(folder_id=None)
        assert len(graph.nodes) == 2

    def test_3Dグラフをフォルダで絞り込める(
        self,
        repository: InMemoryMemoRepository,
        usecase: MemoUsecase,
    ) -> None:
        folder_a = uuid4()
        m1 = Memo(content="in folder", folder_id=folder_a, embedding=_emb([1.0]))
        m2 = Memo(content="no folder", folder_id=None, embedding=_emb([0.5]))
        repository.save(m1)
        repository.save(m2)

        graph = usecase.get_graph_3d_data(
            reduce_fn=_reduce_stub, folder_id=str(folder_a)
        )
        assert len(graph.nodes) == 1
        assert graph.nodes[0].id == str(m1.id)

    def test_カスタム軸3Dグラフをフォルダで絞り込める(
        self,
        repository: InMemoryMemoRepository,
        usecase: MemoUsecase,
    ) -> None:
        folder_a = uuid4()
        m1 = Memo(
            content="Python memo",
            folder_id=folder_a,
            tags=["Python"],
            embedding=_emb([1.0, 0.0, 0.0]),
        )
        m2 = Memo(
            content="Math memo",
            folder_id=None,
            tags=["Python", "数学"],
            embedding=_emb([0.0, 1.0, 0.0]),
        )
        repository.save(m1)
        repository.save(m2)

        graph = usecase.get_graph_3d_custom_axes(
            x_axis="Python", y_axis="Python", z_axis="Python",
            folder_id=str(folder_a),
        )
        assert len(graph.nodes) == 1
        assert graph.nodes[0].id == str(m1.id)

    def test_手動エッジがフォルダ外ノードを含む場合は除外される(
        self,
        repository: InMemoryMemoRepository,
        usecase: MemoUsecase,
        manual_edge_repo: InMemoryManualEdgeRepository,
    ) -> None:
        folder_a = uuid4()
        m1 = Memo(content="in", folder_id=folder_a, embedding=_emb([1.0]))
        m2 = Memo(content="out", folder_id=None, embedding=_emb([0.5]))
        repository.save(m1)
        repository.save(m2)

        # Add manual edge between memos in different folders
        usecase.add_manual_edge(m1.id, m2.id)

        graph = usecase.get_graph_data(folder_id=str(folder_a))
        assert len(graph.nodes) == 1
        # Manual edge should be excluded (target not in filtered set)
        manual_edges = [e for e in graph.edges if e.is_manual]
        assert len(manual_edges) == 0
