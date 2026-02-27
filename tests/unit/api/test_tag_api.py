import pytest
from fastapi.testclient import TestClient

from app.application.tag.tag_usecase import TagUsecase
from app.infrastructure.tag.in_memory_tag_repository import InMemoryTagRepository
from app.presentation.memo.api.memo_api import app
from app.presentation.tag.api.tag_api import get_tag_usecase


@pytest.fixture
def client() -> TestClient:
    usecase = TagUsecase(repository=InMemoryTagRepository())
    app.dependency_overrides[get_tag_usecase] = lambda: usecase
    yield TestClient(app)  # type: ignore[misc]
    app.dependency_overrides.clear()


@pytest.mark.unit
class TestTagAPI:
    def test_タグ作成で201が返る(self, client: TestClient) -> None:
        response = client.post("/tags", json={"name": "Python"})
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Python"
        assert data["parent_id"] is None
        assert "id" in data
        assert "created_at" in data

    def test_親タグ付きでタグ作成できる(self, client: TestClient) -> None:
        parent = client.post("/tags", json={"name": "プログラミング"}).json()
        response = client.post(
            "/tags", json={"name": "Python", "parent_id": parent["id"]}
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Python"
        assert data["parent_id"] == parent["id"]

    def test_タグ一覧取得(self, client: TestClient) -> None:
        client.post("/tags", json={"name": "Python"})
        client.post("/tags", json={"name": "Rust"})
        response = client.get("/tags")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_タグが空の場合は空リストを返す(self, client: TestClient) -> None:
        response = client.get("/tags")
        assert response.status_code == 200
        assert response.json() == []

    def test_タグツリー取得(self, client: TestClient) -> None:
        parent = client.post("/tags", json={"name": "プログラミング"}).json()
        client.post(
            "/tags", json={"name": "Python", "parent_id": parent["id"]}
        )
        response = client.get("/tags/tree")
        assert response.status_code == 200
        tree = response.json()
        assert len(tree) == 1
        assert tree[0]["tag"]["name"] == "プログラミング"
        assert len(tree[0]["children"]) == 1
        assert tree[0]["children"][0]["tag"]["name"] == "Python"

    def test_タグ削除で204が返る(self, client: TestClient) -> None:
        tag = client.post("/tags", json={"name": "削除対象"}).json()
        response = client.delete(f"/tags/{tag['id']}")
        assert response.status_code == 204

    def test_存在しないタグ削除で404が返る(self, client: TestClient) -> None:
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.delete(f"/tags/{fake_id}")
        assert response.status_code == 404

    def test_タグ削除後に一覧から消える(self, client: TestClient) -> None:
        tag = client.post("/tags", json={"name": "消すタグ"}).json()
        client.delete(f"/tags/{tag['id']}")
        response = client.get("/tags")
        assert len(response.json()) == 0
