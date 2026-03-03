import pytest
from fastapi.testclient import TestClient

from app.application.memo.gap_detection_usecase import GapDetectionUsecase
from app.application.memo.memo_usecase import MemoUsecase
from app.domain.memo.entities.memo import Memo
from app.infrastructure.memo.db.repositories.in_memory_memo_repository import (
    InMemoryMemoRepository,
)
from app.presentation.memo.api.memo_api import (
    app,
    get_gap_detection_usecase,
    get_memo_usecase,
)
from tests.conftest import StubAIClient


@pytest.fixture
def _setup() -> tuple[TestClient, Memo, Memo]:
    repository = InMemoryMemoRepository()
    ai_client = StubAIClient()

    memo_usecase = MemoUsecase(repository=repository, ai_client=ai_client)
    gap_detection_usecase = GapDetectionUsecase(
        repository=repository, ai_client=ai_client
    )

    # Seed two memos with embeddings (cosine ≈ 0.5)
    memo_a = Memo(
        content="Python基礎",
        summary="Python",
        embedding=[1.0, 0.0, 0.0],
    )
    memo_b = Memo(
        content="React入門",
        summary="React",
        embedding=[0.5, 0.866, 0.0],
    )
    repository.save(memo_a)
    repository.save(memo_b)

    app.dependency_overrides[get_memo_usecase] = lambda: memo_usecase
    app.dependency_overrides[get_gap_detection_usecase] = (
        lambda: gap_detection_usecase
    )
    client = TestClient(app)
    yield client, memo_a, memo_b  # type: ignore[misc]
    app.dependency_overrides.clear()


@pytest.mark.unit
class TestGapDetectionAPI:
    def test_指定ペアのギャップ検出APIが200を返す(
        self, _setup: tuple[TestClient, Memo, Memo]
    ) -> None:
        client, memo_a, memo_b = _setup

        response = client.post(
            "/memos/graph/gaps",
            json={
                "source_id": str(memo_a.id),
                "target_id": str(memo_b.id),
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "gaps" in data
        assert len(data["gaps"]) == 1
        gap = data["gaps"][0]
        assert gap["source_id"] == str(memo_a.id)
        assert gap["target_id"] == str(memo_b.id)
        assert len(gap["suggestions"]) > 0

    def test_source_idとtarget_idは必須(
        self, _setup: tuple[TestClient, Memo, Memo]
    ) -> None:
        client, _, _ = _setup

        response = client.post("/memos/graph/gaps", json={})

        assert response.status_code == 422
