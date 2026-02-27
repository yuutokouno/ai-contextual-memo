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
def client() -> TestClient:
    repository = InMemoryMemoRepository()
    ai_client = StubAIClient()

    memo_usecase = MemoUsecase(repository=repository, ai_client=ai_client)
    gap_detection_usecase = GapDetectionUsecase(
        repository=repository, ai_client=ai_client
    )

    # Seed two memos with embeddings in the gap similarity range (cosine ≈ 0.5)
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
    yield TestClient(app)  # type: ignore[misc]
    app.dependency_overrides.clear()


@pytest.mark.unit
class TestGapDetectionAPI:
    def test_ギャップ検出APIが200を返す(self, client: TestClient) -> None:
        response = client.post("/memos/graph/gaps")

        assert response.status_code == 200
        data = response.json()
        assert "gaps" in data
        assert len(data["gaps"]) == 1
        gap = data["gaps"][0]
        assert "source_id" in gap
        assert "target_id" in gap
        assert 0.3 <= gap["similarity"] <= 0.6
        assert len(gap["suggestions"]) > 0
        assert gap["suggestions"][0]["title"] == "テスト中間知識"

    def test_max_pairsパラメータが反映される(
        self, client: TestClient
    ) -> None:
        response = client.post(
            "/memos/graph/gaps",
            json={"max_pairs": 0},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["gaps"] == []
