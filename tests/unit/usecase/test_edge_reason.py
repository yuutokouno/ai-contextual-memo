from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from app.application.memo.edge_reason_usecase import EdgeReasonUsecase
from app.infrastructure.memo.db.repositories.in_memory_memo_repository import (
    InMemoryMemoRepository,
)
from tests.conftest import StubAIClient


@pytest.fixture
def repository() -> InMemoryMemoRepository:
    return InMemoryMemoRepository()


@pytest.fixture
def usecase(
    repository: InMemoryMemoRepository, stub_ai_client: StubAIClient
) -> EdgeReasonUsecase:
    return EdgeReasonUsecase(
        repository=repository, ai_client=stub_ai_client
    )


def _create_memo(repository: InMemoryMemoRepository, content: str) -> str:
    """Helper: create a memo in the repository and return its ID as UUID."""
    from app.domain.memo.entities.memo import Memo

    memo = Memo(content=content)
    repository.save(memo)
    return str(memo.id)


@pytest.mark.unit
class TestEdgeReason:
    def test_2つのメモの接続理由を取得できる(
        self,
        usecase: EdgeReasonUsecase,
        repository: InMemoryMemoRepository,
    ) -> None:
        from uuid import UUID

        id_a = _create_memo(repository, "Pythonの基礎")
        id_b = _create_memo(repository, "FastAPIの使い方")

        reason = usecase.get_edge_reason(UUID(id_a), UUID(id_b))

        assert reason is not None
        assert isinstance(reason, str)
        assert len(reason) > 0

    def test_存在しないメモIDではNoneを返す(
        self, usecase: EdgeReasonUsecase
    ) -> None:
        fake_a = uuid4()
        fake_b = uuid4()

        result = usecase.get_edge_reason(fake_a, fake_b)

        assert result is None

    def test_片方のメモが存在しない場合もNoneを返す(
        self,
        usecase: EdgeReasonUsecase,
        repository: InMemoryMemoRepository,
    ) -> None:
        from uuid import UUID

        id_a = _create_memo(repository, "存在するメモ")

        result = usecase.get_edge_reason(UUID(id_a), uuid4())

        assert result is None

    def test_キャッシュが効く(
        self,
        repository: InMemoryMemoRepository,
    ) -> None:
        from uuid import UUID

        mock_ai = MagicMock(spec=StubAIClient)
        mock_ai.explain_connection.return_value = "テスト用の接続理由"

        usecase = EdgeReasonUsecase(
            repository=repository, ai_client=mock_ai
        )

        id_a = _create_memo(repository, "メモA")
        id_b = _create_memo(repository, "メモB")

        # First call — AI should be invoked
        reason1 = usecase.get_edge_reason(UUID(id_a), UUID(id_b))
        # Second call — should hit cache, AI not invoked again
        reason2 = usecase.get_edge_reason(UUID(id_a), UUID(id_b))

        assert reason1 == "テスト用の接続理由"
        assert reason2 == "テスト用の接続理由"
        assert mock_ai.explain_connection.call_count == 1

    def test_メモの順序が逆でもキャッシュヒットする(
        self,
        repository: InMemoryMemoRepository,
    ) -> None:
        from uuid import UUID

        mock_ai = MagicMock(spec=StubAIClient)
        mock_ai.explain_connection.return_value = "テスト用の接続理由"

        usecase = EdgeReasonUsecase(
            repository=repository, ai_client=mock_ai
        )

        id_a = _create_memo(repository, "メモA")
        id_b = _create_memo(repository, "メモB")

        # Call with (a, b) then (b, a) — second should hit cache
        reason1 = usecase.get_edge_reason(UUID(id_a), UUID(id_b))
        reason2 = usecase.get_edge_reason(UUID(id_b), UUID(id_a))

        assert reason1 == reason2
        assert mock_ai.explain_connection.call_count == 1
