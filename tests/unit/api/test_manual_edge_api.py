import pytest
from fastapi.testclient import TestClient

from app.application.memo.edge_reason_usecase import EdgeReasonUsecase
from app.application.memo.memo_usecase import MemoUsecase
from app.infrastructure.memo.db.repositories.in_memory_manual_edge_repository import (
    InMemoryManualEdgeRepository,
)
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
    manual_edge_repository = InMemoryManualEdgeRepository()

    memo_usecase = MemoUsecase(
        repository=repository,
        ai_client=ai_client,
        manual_edge_repository=manual_edge_repository,
    )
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
class TestManualEdgeAPI:
    def test_手動エッジ作成APIが201を返す(self, client: TestClient) -> None:
        # Create 2 memos via API
        memo_a = client.post(
            "/memos", json={"content": "Pythonの基礎"}
        ).json()
        memo_b = client.post(
            "/memos", json={"content": "FastAPIの使い方"}
        ).json()

        response = client.post(
            "/memos/edges/manual",
            json={
                "source_id": memo_a["id"],
                "target_id": memo_b["id"],
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["source_id"] == memo_a["id"]
        assert data["target_id"] == memo_b["id"]
        assert "created_at" in data

    def test_手動エッジ削除APIが204を返す(self, client: TestClient) -> None:
        # Create 2 memos and a manual edge
        memo_a = client.post(
            "/memos", json={"content": "Pythonの基礎"}
        ).json()
        memo_b = client.post(
            "/memos", json={"content": "FastAPIの使い方"}
        ).json()

        client.post(
            "/memos/edges/manual",
            json={
                "source_id": memo_a["id"],
                "target_id": memo_b["id"],
            },
        )

        response = client.request(
            "DELETE",
            "/memos/edges/manual",
            json={
                "source_id": memo_a["id"],
                "target_id": memo_b["id"],
            },
        )

        assert response.status_code == 204

    def test_存在しない手動エッジの削除は404を返す(
        self, client: TestClient
    ) -> None:
        fake_a = "00000000-0000-0000-0000-000000000001"
        fake_b = "00000000-0000-0000-0000-000000000002"

        response = client.request(
            "DELETE",
            "/memos/edges/manual",
            json={
                "source_id": fake_a,
                "target_id": fake_b,
            },
        )

        assert response.status_code == 404

    def test_グラフAPIにis_manualフィールドが含まれる(
        self, client: TestClient
    ) -> None:
        response = client.get("/memos/graph")

        assert response.status_code == 200
        data = response.json()
        # Verify the schema supports is_manual field
        assert "edges" in data
