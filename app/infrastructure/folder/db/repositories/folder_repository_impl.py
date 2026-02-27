from uuid import UUID

from sqlalchemy.orm import Session, sessionmaker

from app.domain.folder.entities.folder import Folder
from app.domain.folder.repositories.folder_repository import IFolderRepository
from app.infrastructure.folder.db.models.folder_model import FolderRow


class PostgresFolderRepository(IFolderRepository):
    """PostgreSQL implementation of IFolderRepository."""

    def __init__(self, session_factory: sessionmaker[Session]) -> None:
        self._session_factory = session_factory

    def save(self, folder: Folder) -> None:
        with self._session_factory() as session:
            row = FolderRow(
                id=folder.id,
                name=folder.name,
                parent_id=folder.parent_id,
                created_at=folder.created_at,
            )
            session.merge(row)
            session.commit()

    def get_all(self) -> list[Folder]:
        with self._session_factory() as session:
            rows = (
                session.query(FolderRow).order_by(FolderRow.created_at.desc()).all()
            )
            return [self._to_domain(row) for row in rows]

    def get_by_id(self, folder_id: UUID) -> Folder | None:
        with self._session_factory() as session:
            row = session.get(FolderRow, folder_id)
            if row is None:
                return None
            return self._to_domain(row)

    def get_children(self, parent_id: UUID) -> list[Folder]:
        with self._session_factory() as session:
            rows = (
                session.query(FolderRow)
                .filter(FolderRow.parent_id == parent_id)
                .order_by(FolderRow.created_at.desc())
                .all()
            )
            return [self._to_domain(row) for row in rows]

    def delete(self, folder_id: UUID) -> bool:
        with self._session_factory() as session:
            row = session.get(FolderRow, folder_id)
            if row is None:
                return False
            session.delete(row)
            session.commit()
            return True

    @staticmethod
    def _to_domain(row: FolderRow) -> Folder:
        return Folder(
            id=row.id,
            name=row.name,
            parent_id=row.parent_id,
            created_at=row.created_at,
        )
