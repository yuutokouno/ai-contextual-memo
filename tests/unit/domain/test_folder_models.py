from uuid import uuid4

import pytest

from app.domain.folder.entities.folder import Folder
from app.infrastructure.folder.in_memory_folder_repository import (
    InMemoryFolderRepository,
)


@pytest.mark.unit
class TestFolderEntity:
    def test_フォルダを名前で作成できる(self) -> None:
        folder = Folder(name="プログラミング")
        assert folder.name == "プログラミング"
        assert folder.parent_id is None

    def test_入れ子フォルダを作成できる(self) -> None:
        parent_id = uuid4()
        folder = Folder(name="Python", parent_id=parent_id)
        assert folder.parent_id == parent_id


@pytest.mark.unit
class TestInMemoryFolderRepository:
    def test_フォルダの保存と取得(self) -> None:
        repo = InMemoryFolderRepository()
        folder = Folder(name="テスト")
        repo.save(folder)
        assert repo.get_by_id(folder.id) == folder

    def test_子フォルダの取得(self) -> None:
        repo = InMemoryFolderRepository()
        parent = Folder(name="親")
        child = Folder(name="子", parent_id=parent.id)
        repo.save(parent)
        repo.save(child)
        assert len(repo.get_children(parent.id)) == 1

    def test_全フォルダ取得(self) -> None:
        repo = InMemoryFolderRepository()
        repo.save(Folder(name="A"))
        repo.save(Folder(name="B"))
        assert len(repo.get_all()) == 2

    def test_フォルダ削除(self) -> None:
        repo = InMemoryFolderRepository()
        folder = Folder(name="削除対象")
        repo.save(folder)
        assert repo.delete(folder.id) is True
        assert repo.get_by_id(folder.id) is None


@pytest.mark.unit
class TestMemoFolderId:
    def test_メモにフォルダIDを設定できる(self) -> None:
        from app.domain.memo.entities.memo import Memo

        folder_id = uuid4()
        memo = Memo(content="test", folder_id=folder_id)
        assert memo.folder_id == folder_id

    def test_フォルダID未設定のメモはNone(self) -> None:
        from app.domain.memo.entities.memo import Memo

        memo = Memo(content="test")
        assert memo.folder_id is None
