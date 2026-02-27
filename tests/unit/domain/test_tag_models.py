from uuid import uuid4

import pytest

from app.domain.tag.entities.tag import Tag
from app.infrastructure.tag.in_memory_tag_repository import InMemoryTagRepository


@pytest.mark.unit
class TestTagEntity:
    def test_タグを名前と親IDで作成できる(self) -> None:
        tag = Tag(name="React")
        assert tag.name == "React"
        assert tag.parent_id is None
        assert tag.id is not None

    def test_親IDを指定してタグを作成できる(self) -> None:
        parent_id = uuid4()
        tag = Tag(name="React Hooks", parent_id=parent_id)
        assert tag.parent_id == parent_id


@pytest.mark.unit
class TestInMemoryTagRepository:
    def test_タグを保存して取得できる(self) -> None:
        repo = InMemoryTagRepository()
        tag = Tag(name="Python")
        repo.save(tag)
        assert repo.get_by_id(tag.id) == tag

    def test_名前でタグを検索できる(self) -> None:
        repo = InMemoryTagRepository()
        tag = Tag(name="Python")
        repo.save(tag)
        assert repo.get_by_name("Python") == tag
        assert repo.get_by_name("Java") is None

    def test_子タグを取得できる(self) -> None:
        repo = InMemoryTagRepository()
        parent = Tag(name="プログラミング")
        child1 = Tag(name="Python", parent_id=parent.id)
        child2 = Tag(name="JavaScript", parent_id=parent.id)
        repo.save(parent)
        repo.save(child1)
        repo.save(child2)
        children = repo.get_children(parent.id)
        assert len(children) == 2

    def test_全タグを取得できる(self) -> None:
        repo = InMemoryTagRepository()
        repo.save(Tag(name="A"))
        repo.save(Tag(name="B"))
        assert len(repo.get_all()) == 2

    def test_タグを削除できる(self) -> None:
        repo = InMemoryTagRepository()
        tag = Tag(name="Python")
        repo.save(tag)
        assert repo.delete(tag.id) is True
        assert repo.get_by_id(tag.id) is None
        assert repo.delete(tag.id) is False
