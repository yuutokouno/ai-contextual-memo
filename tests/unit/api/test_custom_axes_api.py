import pytest
from fastapi.testclient import TestClient

from app.application.memo.edge_reason_usecase import EdgeReasonUsecase
from app.application.memo.memo_usecase import MemoUsecase
from app.domain.memo.entities.memo import Memo
from app.infrastructure.memo.db.repositories.in_memory_memo_repository import (
    InMemoryMemoRepository,
)
from app.presentation.memo.api.memo_api import (
    app,
    get_edge_reason_usecase,
    get_memo_usecase,
)
from tests.conftest import StubAIClient, StubEmbeddingClient


def _make_embedding(base: list[float], dim: int = 384) -> list[float]:
    """Create a deterministic embedding by repeating base values."""
    return (base * ((dim // len(base)) + 1))[:dim]


@pytest.fixture
def _setup() -> (
    tuple[TestClient, InMemoryMemoRepository, MemoUsecase]
):
    repository = InMemoryMemoRepository()
    ai_client = StubAIClient()
    embedding_client = StubEmbeddingClient()

    memo_usecase = MemoUsecase(
        repository=repository,
        ai_client=ai_client,
        embedding_client=embedding_client,
    )
    edge_reason_usecase = EdgeReasonUsecase(
        repository=repository, ai_client=ai_client
    )

    app.dependency_overrides[get_memo_usecase] = lambda: memo_usecase
    app.dependency_overrides[get_edge_reason_usecase] = (
        lambda: edge_reason_usecase
    )
    client = TestClient(app)
    yield client, repository, memo_usecase
    app.dependency_overrides.clear()


@pytest.mark.unit
class TestCustomAxesAPI:
    def test_カスタム軸APIが200を返す(
        self,
        _setup: tuple[TestClient, InMemoryMemoRepository, MemoUsecase],
    ) -> None:
        client, repository, _ = _setup

        # Seed memos directly with tags and embeddings
        memo_a = Memo(
            content="Pythonの基礎",
            tags=["Python"],
            embedding=_make_embedding([1.0, 0.0, 0.0]),
        )
        memo_b = Memo(
            content="数学の基礎",
            tags=["数学"],
            embedding=_make_embedding([0.0, 1.0, 0.0]),
        )
        memo_c = Memo(
            content="物理の基礎",
            tags=["物理学"],
            embedding=_make_embedding([0.0, 0.0, 1.0]),
        )
        repository.save(memo_a)
        repository.save(memo_b)
        repository.save(memo_c)

        response = client.post(
            "/memos/graph/3d/custom-axes",
            json={
                "x_axis": "Python",
                "y_axis": "数学",
                "z_axis": "物理学",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "nodes" in data
        assert "edges" in data
        assert len(data["nodes"]) == 3
        for node in data["nodes"]:
            pos = node["position"]
            assert -20.0 <= pos["x"] <= 20.0
            assert -20.0 <= pos["y"] <= 20.0
            assert -20.0 <= pos["z"] <= 20.0

    def test_軸タグ不一致で空を返す(
        self,
        _setup: tuple[TestClient, InMemoryMemoRepository, MemoUsecase],
    ) -> None:
        client, repository, _ = _setup

        memo = Memo(
            content="Pythonの基礎",
            tags=["Python"],
            embedding=_make_embedding([1.0, 0.0, 0.0]),
        )
        repository.save(memo)

        response = client.post(
            "/memos/graph/3d/custom-axes",
            json={
                "x_axis": "Python",
                "y_axis": "存在しないタグ",
                "z_axis": "物理学",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert len(data["nodes"]) == 0
        assert len(data["edges"]) == 0
