import pytest
from fastapi.testclient import TestClient

from app.application.memo.memo_usecase import MemoUsecase
from app.infrastructure.memo.db.repositories.in_memory_memo_repository import (
    InMemoryMemoRepository,
)
from app.presentation.memo.api.memo_api import app, get_memo_usecase
from tests.conftest import StubAIClient


@pytest.fixture
def client() -> TestClient:
    repository = InMemoryMemoRepository()
    ai_client = StubAIClient()
    memo_usecase = MemoUsecase(repository=repository, ai_client=ai_client)
    app.dependency_overrides[get_memo_usecase] = lambda: memo_usecase
    yield TestClient(app)  # type: ignore[misc]
    app.dependency_overrides.clear()


@pytest.mark.unit
class TestAnalyzeMemoAPI:
    def test_メモ解析APIが200を返す(self, client: TestClient) -> None:
        memo = client.post("/memos", json={"content": "テスト内容"}).json()
        assert memo["summary"] is None

        response = client.post(f"/memos/{memo['id']}/analyze")

        assert response.status_code == 200
        data = response.json()
        assert data["summary"] is not None
        assert len(data["tags"]) > 0

    def test_存在しないメモIDで404(self, client: TestClient) -> None:
        response = client.post(
            "/memos/00000000-0000-0000-0000-000000000001/analyze"
        )
        assert response.status_code == 404
