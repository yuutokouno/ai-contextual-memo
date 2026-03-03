import pytest

from app.application.memo.memo_usecase import MemoUsecase
from app.domain.memo.entities.memo import Memo
from app.infrastructure.memo.db.repositories.in_memory_memo_repository import (
    InMemoryMemoRepository,
)
from tests.conftest import StubAIClient, StubEmbeddingClient


@pytest.fixture
def repository() -> InMemoryMemoRepository:
    return InMemoryMemoRepository()


@pytest.fixture
def usecase(
    repository: InMemoryMemoRepository,
    stub_ai_client: StubAIClient,
    stub_embedding_client: StubEmbeddingClient,
) -> MemoUsecase:
    return MemoUsecase(
        repository=repository,
        ai_client=stub_ai_client,
        embedding_client=stub_embedding_client,
    )


def _make_embedding(base: list[float], dim: int = 384) -> list[float]:
    """Create a deterministic embedding by repeating base values."""
    return (base * ((dim // len(base)) + 1))[:dim]


@pytest.mark.unit
class TestCustomAxes:
    def test_カスタム軸で3Dグラフを生成できる(
        self,
        repository: InMemoryMemoRepository,
        usecase: MemoUsecase,
    ) -> None:
        # Create memos with known tags and embeddings
        memo_a = Memo(
            content="Python basics",
            tags=["Python"],
            embedding=_make_embedding([1.0, 0.0, 0.0]),
        )
        memo_b = Memo(
            content="Math fundamentals",
            tags=["数学"],
            embedding=_make_embedding([0.0, 1.0, 0.0]),
        )
        memo_c = Memo(
            content="Physics intro",
            tags=["物理学"],
            embedding=_make_embedding([0.0, 0.0, 1.0]),
        )
        repository.save(memo_a)
        repository.save(memo_b)
        repository.save(memo_c)

        graph = usecase.get_graph_3d_custom_axes(
            x_axis="Python", y_axis="数学", z_axis="物理学"
        )

        assert len(graph.nodes) == 3
        for node in graph.nodes:
            assert hasattr(node, "position")
            assert -20.0 <= node.position.x <= 20.0
            assert -20.0 <= node.position.y <= 20.0
            assert -20.0 <= node.position.z <= 20.0

    def test_軸タグに該当メモがない場合は空を返す(
        self,
        repository: InMemoryMemoRepository,
        usecase: MemoUsecase,
    ) -> None:
        memo = Memo(
            content="Python basics",
            tags=["Python"],
            embedding=_make_embedding([1.0, 0.0, 0.0]),
        )
        repository.save(memo)

        # "不明なタグ" does not exist in any memo
        graph = usecase.get_graph_3d_custom_axes(
            x_axis="Python", y_axis="不明なタグ", z_axis="物理学"
        )

        assert len(graph.nodes) == 0
        assert len(graph.edges) == 0

    def test_embeddingがないメモは除外される(
        self,
        repository: InMemoryMemoRepository,
        usecase: MemoUsecase,
    ) -> None:
        memo_with = Memo(
            content="Python basics",
            tags=["Python", "数学"],
            embedding=_make_embedding([1.0, 0.5, 0.0]),
        )
        memo_without = Memo(
            content="No embedding",
            tags=["Python"],
            embedding=None,
        )
        repository.save(memo_with)
        repository.save(memo_without)

        graph = usecase.get_graph_3d_custom_axes(
            x_axis="Python", y_axis="数学", z_axis="Python"
        )

        # Only the memo with embedding is included as a node
        assert len(graph.nodes) == 1
        assert graph.nodes[0].id == str(memo_with.id)

    def test_座標がスケール範囲内に収まる(
        self,
        repository: InMemoryMemoRepository,
        usecase: MemoUsecase,
    ) -> None:
        # Create multiple memos with the same tag and varied embeddings
        for i in range(5):
            val = (i + 1) / 5.0
            memo = Memo(
                content=f"memo_{i}",
                tags=["共通タグ"],
                embedding=_make_embedding([val, 1.0 - val, val * 0.5]),
            )
            repository.save(memo)

        graph = usecase.get_graph_3d_custom_axes(
            x_axis="共通タグ", y_axis="共通タグ", z_axis="共通タグ"
        )

        assert len(graph.nodes) == 5
        for node in graph.nodes:
            assert -20.0 <= node.position.x <= 20.0
            assert -20.0 <= node.position.y <= 20.0
            assert -20.0 <= node.position.z <= 20.0

    def test_メモがゼロ件の場合は空グラフを返す(
        self,
        repository: InMemoryMemoRepository,
        usecase: MemoUsecase,
    ) -> None:
        graph = usecase.get_graph_3d_custom_axes(
            x_axis="Python", y_axis="数学", z_axis="物理学"
        )

        assert len(graph.nodes) == 0
        assert len(graph.edges) == 0
