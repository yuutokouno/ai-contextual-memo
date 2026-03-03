from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app.application.memo.memo_usecase import MemoUsecase
from app.domain.memo.entities.memo import Memo
from app.infrastructure.memo.db.repositories.in_memory_memo_repository import (
    InMemoryMemoRepository,
)
from app.presentation.memo.api.memo_api import app, get_memo_usecase
from tests.conftest import StubAIClient, StubEmbeddingClient


def _emb(base: list[float], dim: int = 384) -> list[float]:
    return (base * ((dim // len(base)) + 1))[:dim]


@pytest.fixture
def _setup() -> tuple[TestClient, InMemoryMemoRepository, MemoUsecase]:
    repository = InMemoryMemoRepository()
    ai_client = StubAIClient()
    embedding_client = StubEmbeddingClient()

    memo_usecase = MemoUsecase(
        repository=repository,
        ai_client=ai_client,
        embedding_client=embedding_client,
    )

    app.dependency_overrides[get_memo_usecase] = lambda: memo_usecase
    client = TestClient(app)
    yield client, repository, memo_usecase
    app.dependency_overrides.clear()


@pytest.mark.unit
class TestGraphFolderFilterAPI:
    def test_2Dグラフをfolder_idクエリで絞り込める(
        self,
        _setup: tuple[TestClient, InMemoryMemoRepository, MemoUsecase],
    ) -> None:
        client, repository, _ = _setup
        folder_a = uuid4()
        m1 = Memo(content="in", folder_id=folder_a, embedding=_emb([1.0]))
        m2 = Memo(content="out", folder_id=None, embedding=_emb([0.5]))
        repository.save(m1)
        repository.save(m2)

        resp = client.get(f"/memos/graph?folder_id={folder_a}")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["nodes"]) == 1
        assert data["nodes"][0]["id"] == str(m1.id)

    def test_3Dグラフをfolder_idクエリで絞り込める(
        self,
        _setup: tuple[TestClient, InMemoryMemoRepository, MemoUsecase],
    ) -> None:
        client, repository, _ = _setup
        folder_a = uuid4()
        m1 = Memo(content="in", folder_id=folder_a, embedding=_emb([1.0]))
        m2 = Memo(content="out", folder_id=None, embedding=_emb([0.5]))
        repository.save(m1)
        repository.save(m2)

        resp = client.get(f"/memos/graph/3d?folder_id={folder_a}")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["nodes"]) == 1
        assert data["nodes"][0]["id"] == str(m1.id)

    def test_カスタム軸にfolder_idを渡して絞り込める(
        self,
        _setup: tuple[TestClient, InMemoryMemoRepository, MemoUsecase],
    ) -> None:
        client, repository, _ = _setup
        folder_a = uuid4()
        m1 = Memo(
            content="Python", folder_id=folder_a, tags=["Python"],
            embedding=_emb([1.0, 0.0]),
        )
        m2 = Memo(
            content="Math", folder_id=None, tags=["Python", "数学"],
            embedding=_emb([0.0, 1.0]),
        )
        repository.save(m1)
        repository.save(m2)

        resp = client.post(
            "/memos/graph/3d/custom-axes",
            json={
                "x_axis": "Python",
                "y_axis": "Python",
                "z_axis": "Python",
                "folder_id": str(folder_a),
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert len(data["nodes"]) == 1
        assert data["nodes"][0]["id"] == str(m1.id)
