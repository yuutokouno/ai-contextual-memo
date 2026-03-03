import pytest
from fastapi.testclient import TestClient

from app.application.folder.folder_usecase import FolderUsecase
from app.infrastructure.folder.in_memory_folder_repository import (
    InMemoryFolderRepository,
)
from app.presentation.folder.api.folder_api import get_folder_usecase
from app.presentation.memo.api.memo_api import app


@pytest.fixture
def client() -> TestClient:
    usecase = FolderUsecase(repository=InMemoryFolderRepository())
    app.dependency_overrides[get_folder_usecase] = lambda: usecase
    yield TestClient(app)  # type: ignore[misc]
    app.dependency_overrides.clear()


@pytest.mark.unit
class TestFolderAPI:
    def test_フォルダ作成で201が返る(self, client: TestClient) -> None:
        response = client.post("/folders", json={"name": "勉強ノート"})
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "勉強ノート"
        assert data["parent_id"] is None
        assert "id" in data
        assert "created_at" in data

    def test_親フォルダ付きでフォルダ作成できる(self, client: TestClient) -> None:
        parent = client.post("/folders", json={"name": "ルート"}).json()
        response = client.post(
            "/folders", json={"name": "サブフォルダ", "parent_id": parent["id"]}
        )
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "サブフォルダ"
        assert data["parent_id"] == parent["id"]

    def test_フォルダ一覧取得(self, client: TestClient) -> None:
        client.post("/folders", json={"name": "フォルダA"})
        client.post("/folders", json={"name": "フォルダB"})
        response = client.get("/folders")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_フォルダが空の場合は空リストを返す(self, client: TestClient) -> None:
        response = client.get("/folders")
        assert response.status_code == 200
        assert response.json() == []

    def test_フォルダツリー取得(self, client: TestClient) -> None:
        parent = client.post("/folders", json={"name": "親フォルダ"}).json()
        client.post(
            "/folders", json={"name": "子フォルダ", "parent_id": parent["id"]}
        )
        response = client.get("/folders/tree")
        assert response.status_code == 200
        tree = response.json()
        assert len(tree) == 1
        assert tree[0]["folder"]["name"] == "親フォルダ"
        assert len(tree[0]["children"]) == 1
        assert tree[0]["children"][0]["folder"]["name"] == "子フォルダ"

    def test_フォルダ名変更(self, client: TestClient) -> None:
        folder = client.post("/folders", json={"name": "旧名"}).json()
        response = client.patch(
            f"/folders/{folder['id']}", json={"name": "新名"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "新名"
        assert data["id"] == folder["id"]

    def test_存在しないフォルダの名前変更で404が返る(
        self, client: TestClient
    ) -> None:
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.patch(f"/folders/{fake_id}", json={"name": "新名"})
        assert response.status_code == 404

    def test_フォルダ削除で204が返る(self, client: TestClient) -> None:
        folder = client.post("/folders", json={"name": "削除対象"}).json()
        response = client.delete(f"/folders/{folder['id']}")
        assert response.status_code == 204

    def test_存在しないフォルダ削除で404が返る(self, client: TestClient) -> None:
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.delete(f"/folders/{fake_id}")
        assert response.status_code == 404

    def test_フォルダ削除後に一覧から消える(self, client: TestClient) -> None:
        folder = client.post("/folders", json={"name": "消すフォルダ"}).json()
        client.delete(f"/folders/{folder['id']}")
        response = client.get("/folders")
        assert len(response.json()) == 0
