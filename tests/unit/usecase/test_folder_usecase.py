import pytest

from app.application.folder.folder_usecase import FolderUsecase
from app.infrastructure.folder.in_memory_folder_repository import (
    InMemoryFolderRepository,
)


@pytest.mark.unit
class TestFolderUsecase:
    @pytest.fixture
    def usecase(self) -> FolderUsecase:
        return FolderUsecase(repository=InMemoryFolderRepository())

    def test_フォルダを作成できる(self, usecase: FolderUsecase) -> None:
        folder = usecase.create_folder("プログラミング")
        assert folder.name == "プログラミング"

    def test_フォルダツリーを取得できる(self, usecase: FolderUsecase) -> None:
        parent = usecase.create_folder("親")
        usecase.create_folder("子", parent_id=parent.id)
        tree = usecase.get_folder_tree()
        assert len(tree) >= 1
        assert len(tree[0].children) == 1

    def test_フォルダをリネームできる(self, usecase: FolderUsecase) -> None:
        folder = usecase.create_folder("old_name")
        renamed = usecase.rename_folder(folder.id, "new_name")
        assert renamed is not None
        assert renamed.name == "new_name"

    def test_フォルダを削除できる(self, usecase: FolderUsecase) -> None:
        folder = usecase.create_folder("削除対象")
        assert usecase.delete_folder(folder.id) is True
