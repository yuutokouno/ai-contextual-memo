from __future__ import annotations

import os
from typing import TYPE_CHECKING

from dotenv import load_dotenv

if TYPE_CHECKING:
    from sqlalchemy.orm import Session, sessionmaker

from app.application.folder.folder_usecase import FolderUsecase
from app.application.memo.edge_reason_usecase import EdgeReasonUsecase
from app.application.memo.gap_detection_usecase import GapDetectionUsecase
from app.application.memo.memo_usecase import MemoUsecase
from app.application.tag.tag_usecase import TagUsecase
from app.domain.folder.repositories.folder_repository import IFolderRepository
from app.domain.memo.repositories.memo_repository import IMemoRepository
from app.domain.memo.services.embedding_client import IEmbeddingClient
from app.domain.tag.repositories.tag_repository import ITagRepository
from app.infrastructure.folder.in_memory_folder_repository import (
    InMemoryFolderRepository,
)
from app.infrastructure.memo.db.database import create_session_factory
from app.infrastructure.memo.db.repositories.in_memory_manual_edge_repository import (
    InMemoryManualEdgeRepository,
)
from app.infrastructure.memo.db.repositories.in_memory_memo_repository import (
    InMemoryMemoRepository,
)
from app.infrastructure.memo.db.repositories.memo_repository_impl import (
    PostgresMemoRepository,
)
from app.infrastructure.memo.external.claude_client import ClaudeClient
from app.infrastructure.tag.in_memory_tag_repository import InMemoryTagRepository

load_dotenv(override=True)


def _create_pg_tag_repo(
    session_factory: sessionmaker[Session],
) -> ITagRepository:
    from app.infrastructure.tag.db.repositories.tag_repository_impl import (
        PostgresTagRepository,
    )

    return PostgresTagRepository(session_factory)


def _create_pg_folder_repo(
    session_factory: sessionmaker[Session],
) -> IFolderRepository:
    from app.infrastructure.folder.db.repositories.folder_repository_impl import (
        PostgresFolderRepository,
    )

    return PostgresFolderRepository(session_factory)


def _create_embedding_client() -> IEmbeddingClient | None:
    provider = os.environ.get("EMBEDDING_PROVIDER", "")
    if not provider:
        return None

    if provider == "openai":
        from app.infrastructure.memo.external.openai_embedding import (
            OpenAIEmbeddingClient,
        )

        return OpenAIEmbeddingClient(
            api_key=os.environ["OPENAI_API_KEY"],
        )

    from app.infrastructure.memo.external.local_embedding import (
        LocalEmbeddingClient,
    )

    return LocalEmbeddingClient()


class Container:
    """DI container that wires concrete implementations to interfaces."""

    def __init__(self) -> None:
        api_key = os.environ.get("ANTHROPIC_API_KEY", "")
        database_url = os.environ.get("DATABASE_URL", "")

        self._repository: IMemoRepository
        self._tag_repository: ITagRepository
        self._folder_repository: IFolderRepository

        if database_url:
            session_factory = create_session_factory(database_url)
            self._repository = PostgresMemoRepository(session_factory)
            self._tag_repository = _create_pg_tag_repo(
                session_factory,
            )
            self._folder_repository = _create_pg_folder_repo(
                session_factory,
            )
        else:
            self._repository = InMemoryMemoRepository()
            self._tag_repository = InMemoryTagRepository()
            self._folder_repository = InMemoryFolderRepository()

        self._ai_client = ClaudeClient(api_key=api_key)
        self._embedding_client = _create_embedding_client()
        self._manual_edge_repository = InMemoryManualEdgeRepository()
        self._memo_usecase = MemoUsecase(
            repository=self._repository,
            ai_client=self._ai_client,
            embedding_client=self._embedding_client,
            tag_repository=self._tag_repository,
            manual_edge_repository=self._manual_edge_repository,
        )
        self._tag_usecase = TagUsecase(repository=self._tag_repository)
        self._folder_usecase = FolderUsecase(repository=self._folder_repository)
        self._edge_reason_usecase = EdgeReasonUsecase(
            repository=self._repository, ai_client=self._ai_client
        )
        self._gap_detection_usecase = GapDetectionUsecase(
            repository=self._repository,
            ai_client=self._ai_client,
            embedding_client=self._embedding_client,
        )

    @property
    def memo_usecase(self) -> MemoUsecase:
        return self._memo_usecase

    @property
    def tag_usecase(self) -> TagUsecase:
        return self._tag_usecase

    @property
    def folder_usecase(self) -> FolderUsecase:
        return self._folder_usecase

    @property
    def edge_reason_usecase(self) -> EdgeReasonUsecase:
        return self._edge_reason_usecase

    @property
    def gap_detection_usecase(self) -> GapDetectionUsecase:
        return self._gap_detection_usecase


container = Container()
