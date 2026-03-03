from app.domain.memo.entities.memo import Memo
from app.domain.memo.services.ai_client import (
    IAIClient,
    MemoAnalysisResult,
    SearchResult,
)


class NullAIClient(IAIClient):
    """No-op AI client used when no API key is configured."""

    def analyze_memo(
        self, content: str, existing_tags: list[str] | None = None
    ) -> MemoAnalysisResult:
        return MemoAnalysisResult(summary=content[:50], tags=[])

    def search_memos(self, query: str, memos: list[Memo]) -> SearchResult:
        return SearchResult(
            answer="AI client is not configured",
            related_memo_ids=[],
        )

    def explain_connection(
        self, memo_a_content: str, memo_b_content: str
    ) -> str:
        return "関連性の説明はAIクライアントが必要です"

    def suggest_gap_knowledge(
        self, memo_a_content: str, memo_b_content: str
    ) -> list[dict[str, str]]:
        return []
