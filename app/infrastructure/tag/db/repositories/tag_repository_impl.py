from uuid import UUID

from sqlalchemy.orm import Session, sessionmaker

from app.domain.tag.entities.tag import Tag
from app.domain.tag.repositories.tag_repository import ITagRepository
from app.infrastructure.tag.db.models.tag_model import TagRow


class PostgresTagRepository(ITagRepository):
    """PostgreSQL implementation of ITagRepository."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def save(self, tag: Tag) -> None:
        with self._session_factory() as session:
            row = TagRow(
                id=tag.id,
                name=tag.name,
                parent_id=tag.parent_id,
                created_at=tag.created_at,
            )
            session.merge(row)
            session.commit()

    def get_all(self) -> list[Tag]:
        with self._session_factory() as session:
            rows = session.query(TagRow).order_by(TagRow.created_at.desc()).all()
            return [self._to_domain(row) for row in rows]

    def get_by_id(self, tag_id: UUID) -> Tag | None:
        with self._session_factory() as session:
            row = session.get(TagRow, tag_id)
            if row is None:
                return None
            return self._to_domain(row)

    def get_by_name(self, name: str) -> Tag | None:
        with self._session_factory() as session:
            row = session.query(TagRow).filter(TagRow.name == name).first()
            if row is None:
                return None
            return self._to_domain(row)

    def get_children(self, parent_id: UUID) -> list[Tag]:
        with self._session_factory() as session:
            rows = (
                session.query(TagRow)
                .filter(TagRow.parent_id == parent_id)
                .order_by(TagRow.created_at.desc())
                .all()
            )
            return [self._to_domain(row) for row in rows]

    def delete(self, tag_id: UUID) -> bool:
        with self._session_factory() as session:
            row = session.get(TagRow, tag_id)
            if row is None:
                return False
            session.delete(row)
            session.commit()
            return True

    @staticmethod
    def _to_domain(row: TagRow) -> Tag:
        return Tag(
            id=row.id,
            name=row.name,
            parent_id=row.parent_id,
            created_at=row.created_at,
        )
