import pytest
from fastapi.testclient import TestClient

from app.application.memo.edge_reason_usecase import EdgeReasonUsecase
from app.application.memo.memo_usecase import MemoUsecase
from app.infrastructure.memo.db.repositories.in_memory_memo_repository import (
    InMemoryMemoRepository,
)
from app.presentation.memo.api.memo_api import (
    app,
    get_edge_reason_usecase,
    get_memo_usecase,
)
from tests.conftest import StubAIClient


@pytest.fixture
def client() -> TestClient:
    repository = InMemoryMemoRepository()
    ai_client = StubAIClient()

    memo_usecase = MemoUsecase(repository=repository, ai_client=ai_client)
    edge_reason_usecase = EdgeReasonUsecase(
        repository=repository, ai_client=ai_client
    )

    app.dependency_overrides[get_memo_usecase] = lambda: memo_usecase
    app.dependency_overrides[get_edge_reason_usecase] = (
        lambda: edge_reason_usecase
    )
    yield TestClient(app)  # type: ignore[misc]
    app.dependency_overrides.clear()


@pytest.mark.unit
class TestEdgeReasonAPI:
    def test_エッジ理由APIが200を返す(self, client: TestClient) -> None:
        # Create 2 memos via API
        memo_a = client.post(
            "/memos", json={"content": "Pythonの基礎"}
        ).json()
        memo_b = client.post(
            "/memos", json={"content": "FastAPIの使い方"}
        ).json()

        response = client.get(
            f"/memos/edges/{memo_a['id']}/{memo_b['id']}/reason"
        )

        assert response.status_code == 200
        data = response.json()
        assert data["source_id"] == memo_a["id"]
        assert data["target_id"] == memo_b["id"]
        assert isinstance(data["reason"], str)
        assert len(data["reason"]) > 0

    def test_存在しないメモで404(self, client: TestClient) -> None:
        fake_a = "00000000-0000-0000-0000-000000000001"
        fake_b = "00000000-0000-0000-0000-000000000002"

        response = client.get(f"/memos/edges/{fake_a}/{fake_b}/reason")

        assert response.status_code == 404
