from uuid import UUID

from app.domain.tag.entities.tag import Tag
from app.domain.tag.repositories.tag_repository import ITagRepository


class TagTreeNode:
    """Tag with children for tree representation."""

    def __init__(self, tag: Tag, children: list["TagTreeNode"] | None = None) -> None:
        self.tag = tag
        self.children = children or []


class TagUsecase:
    def __init__(self, repository: ITagRepository) -> None:
        self._repository = repository

    def create_tag(self, name: str, parent_id: UUID | None = None) -> Tag:
        tag = Tag(name=name, parent_id=parent_id)
        self._repository.save(tag)
        return tag

    def get_or_create_tag(self, name: str, parent_id: UUID | None = None) -> Tag:
        existing = self._repository.get_by_name(name)
        if existing is not None:
            return existing
        return self.create_tag(name, parent_id)

    def get_all_tags(self) -> list[Tag]:
        return self._repository.get_all()

    def get_tag_tree(self) -> list[TagTreeNode]:
        all_tags = self._repository.get_all()
        roots = [t for t in all_tags if t.parent_id is None]
        return [self._build_subtree(root, all_tags) for root in roots]

    def _build_subtree(self, tag: Tag, all_tags: list[Tag]) -> TagTreeNode:
        children = [t for t in all_tags if t.parent_id == tag.id]
        child_nodes = [self._build_subtree(c, all_tags) for c in children]
        return TagTreeNode(tag=tag, children=child_nodes)

    def delete_tag(self, tag_id: UUID) -> bool:
        return self._repository.delete(tag_id)
