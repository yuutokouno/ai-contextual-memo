import pytest

from app.application.tag.tag_usecase import TagUsecase
from app.infrastructure.tag.in_memory_tag_repository import InMemoryTagRepository


@pytest.mark.unit
class TestTagUsecase:
    @pytest.fixture
    def usecase(self) -> TagUsecase:
        return TagUsecase(repository=InMemoryTagRepository())

    def test_タグを作成できる(self, usecase: TagUsecase) -> None:
        tag = usecase.create_tag("Python")
        assert tag.name == "Python"
        assert tag.parent_id is None

    def test_親タグ付きで作成できる(self, usecase: TagUsecase) -> None:
        parent = usecase.create_tag("プログラミング")
        child = usecase.create_tag("Python", parent_id=parent.id)
        assert child.parent_id == parent.id

    def test_同じ名前のタグは既存を返す(self, usecase: TagUsecase) -> None:
        tag1 = usecase.get_or_create_tag("Python")
        tag2 = usecase.get_or_create_tag("Python")
        assert tag1.id == tag2.id

    def test_タグツリーを取得できる(self, usecase: TagUsecase) -> None:
        parent = usecase.create_tag("プログラミング")
        usecase.create_tag("Python", parent_id=parent.id)
        usecase.create_tag("JavaScript", parent_id=parent.id)
        tree = usecase.get_tag_tree()
        assert len(tree) >= 1
        assert len(tree[0].children) == 2
