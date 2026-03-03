from uuid import uuid4

import pytest

from app.application.memo.memo_usecase import MemoUsecase
from app.infrastructure.memo.db.repositories.in_memory_memo_repository import (
    InMemoryMemoRepository,
)
from tests.conftest import FailingAIClient, StubAIClient


@pytest.fixture
def repository() -> InMemoryMemoRepository:
    return InMemoryMemoRepository()


@pytest.fixture
def usecase(
    repository: InMemoryMemoRepository, stub_ai_client: StubAIClient
) -> MemoUsecase:
    return MemoUsecase(repository=repository, ai_client=stub_ai_client)


@pytest.mark.unit
class TestAnalyzeMemo:
    def test_メモをAI解析するとsummaryとtagsが設定される(
        self, usecase: MemoUsecase
    ) -> None:
        memo = usecase.create_memo("Python is great")
        assert memo.summary is None

        analyzed = usecase.analyze_memo(memo.id)

        assert analyzed is not None
        assert analyzed.summary is not None
        assert len(analyzed.tags) > 0

    def test_存在しないメモIDの解析はNoneを返す(self, usecase: MemoUsecase) -> None:
        result = usecase.analyze_memo(uuid4())
        assert result is None

    def test_AI障害時に解析エラーが伝播する(
        self,
        repository: InMemoryMemoRepository,
        stub_ai_client: StubAIClient,
        failing_ai_client: FailingAIClient,
    ) -> None:
        # Create memo with working AI (create_memo no longer uses AI)
        usecase_ok = MemoUsecase(repository=repository, ai_client=stub_ai_client)
        memo = usecase_ok.create_memo("will fail")

        # Try to analyze with failing AI
        usecase_fail = MemoUsecase(repository=repository, ai_client=failing_ai_client)
        with pytest.raises(RuntimeError, match="AI service unavailable"):
            usecase_fail.analyze_memo(memo.id)
