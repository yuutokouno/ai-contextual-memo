import json
import logging
import re

from anthropic import Anthropic
from anthropic.types import TextBlock

from app.domain.memo.entities.memo import Memo
from app.domain.memo.services.ai_client import (
    IAIClient,
    MemoAnalysisResult,
    SearchResult,
)

logger = logging.getLogger(__name__)

ANALYZE_SYSTEM_PROMPT = (
    "あなたは優秀なメモ整理アシスタントです。"
    "入力されたテキストを要約し、関連するタグをJSON形式で出力してください。\n"
    "タグのルール:\n"
    "- タグは最大3個まで\n"
    "- 広いカテゴリ名にすること（例: ×「シュレーディンガーの猫」→ ○「量子力学」）\n"
    "- 具体的すぎる単語やフレーズはタグにしない\n"
    "JSONのみを返し、それ以外のテキストは含めないでください。\n"
    '形式: {"summary": "要約文", "tags": ["tag1", "tag2", "tag3"]}'
)

SEARCH_SYSTEM_PROMPT = (
    "あなたは優秀なメモ検索アシスタントです。"
    "ユーザーのメモ一覧と検索クエリが与えられます。"
    "クエリに文脈的に関連するメモを見つけ、回答を生成してください。"
    "JSONのみを返し、それ以外のテキストは含めないでください。"
    '形式: {"answer": "回答文", "related_memo_ids": ["id1", "id2"]}'
)

EXPLAIN_CONNECTION_SYSTEM_PROMPT = (
    "あなたは優秀なメモ分析アシスタントです。"
    "以下の2つのメモの関連性を1文で日本語で説明してください。"
    "説明文のみを返し、それ以外のテキストは含めないでください。"
)

GAP_KNOWLEDGE_SYSTEM_PROMPT = (
    "あなたは優秀な知識分析アシスタントです。"
    "以下の2つのメモの間にある知識ギャップを分析してください。"
    "これらのメモを繋ぐ中間的な知識トピックを1〜3個提案してください。"
    "JSON配列で返してください: "
    '[{"title": "トピック名", '
    '"description": "なぜこの知識が必要かの説明"}]'
    "JSON配列のみを返し、それ以外のテキストは含めないでください。"
)

MODEL = "claude-haiku-4-5-20251001"


def _extract_json(text: str) -> dict:  # type: ignore[type-arg]
    """Extract JSON object from text that may contain markdown fences."""
    # Try direct parse first
    try:
        return json.loads(text)  # type: ignore[no-any-return]
    except json.JSONDecodeError:
        pass

    # Try extracting from markdown code block
    match = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL)
    if match:
        return json.loads(match.group(1))  # type: ignore[no-any-return]

    # Try finding first { ... }
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        return json.loads(match.group(0))  # type: ignore[no-any-return]

    msg = f"No valid JSON found in response: {text[:200]}"
    raise ValueError(msg)


def _extract_json_array(text: str) -> list[dict[str, str]]:
    """Extract JSON array from text that may contain markdown fences."""
    # Try direct parse first
    try:
        result = json.loads(text)
        if isinstance(result, list):
            return result
    except json.JSONDecodeError:
        pass

    # Try extracting from markdown code block
    match = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL)
    if match:
        result = json.loads(match.group(1))
        if isinstance(result, list):
            return result

    # Try finding first [ ... ]
    match = re.search(r"\[.*\]", text, re.DOTALL)
    if match:
        result = json.loads(match.group(0))
        if isinstance(result, list):
            return result

    msg = f"No valid JSON array found in response: {text[:200]}"
    raise ValueError(msg)


class ClaudeClient(IAIClient):
    """Claude API implementation of IAIClient."""

    def __init__(self, api_key: str) -> None:
        self._client = Anthropic(api_key=api_key)

    def analyze_memo(
        self, content: str, existing_tags: list[str] | None = None
    ) -> MemoAnalysisResult:
        system_prompt = ANALYZE_SYSTEM_PROMPT
        if existing_tags:
            system_prompt += (
                f"\n既存タグ一覧: {', '.join(existing_tags)}\n"
                "重要: 既存タグを最優先で再利用してください。"
                "既存タグで十分な場合は新規タグを作らないでください。"
                "新規タグが必要な場合のみ、広いカテゴリ名で提案してください。\n"
                '形式: {"summary": "要約文", "tags": ["existing_tag1"], '
                '"new_tags": [{"name": "新タグ名", "parent": "親タグ名"}]}'
            )

        response = self._client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=system_prompt,
            messages=[{"role": "user", "content": content}],
        )

        first_block = response.content[0]
        if not isinstance(first_block, TextBlock):
            msg = f"Expected TextBlock, got {type(first_block).__name__}"
            raise TypeError(msg)

        parsed = _extract_json(first_block.text)

        return MemoAnalysisResult(
            summary=parsed["summary"],
            tags=parsed.get("tags", []),
            new_tags=parsed.get("new_tags", []),
        )

    @staticmethod
    def _format_memo(m: Memo) -> str:
        summary = m.summary or "未生成"
        tags = ", ".join(m.tags)
        return f"ID: {m.id}\n内容: {m.content}\n要約: {summary}\nタグ: {tags}"

    def search_memos(self, query: str, memos: list[Memo]) -> SearchResult:
        memo_texts = "\n---\n".join(self._format_memo(m) for m in memos)

        user_message = f"## メモ一覧\n{memo_texts}\n\n## 検索クエリ\n{query}"

        response = self._client.messages.create(
            model=MODEL,
            max_tokens=2048,
            system=SEARCH_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
        )

        first_block = response.content[0]
        if not isinstance(first_block, TextBlock):
            msg = f"Expected TextBlock, got {type(first_block).__name__}"
            raise TypeError(msg)

        parsed = _extract_json(first_block.text)

        return SearchResult(
            answer=parsed["answer"],
            related_memo_ids=parsed.get("related_memo_ids", []),
        )

    def explain_connection(
        self, memo_a_content: str, memo_b_content: str
    ) -> str:
        user_message = f"メモA: {memo_a_content}\nメモB: {memo_b_content}"

        response = self._client.messages.create(
            model=MODEL,
            max_tokens=256,
            system=EXPLAIN_CONNECTION_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
        )

        first_block = response.content[0]
        if not isinstance(first_block, TextBlock):
            msg = f"Expected TextBlock, got {type(first_block).__name__}"
            raise TypeError(msg)

        return first_block.text.strip()

    def suggest_gap_knowledge(
        self, memo_a_content: str, memo_b_content: str
    ) -> list[dict[str, str]]:
        user_message = f"メモA: {memo_a_content}\nメモB: {memo_b_content}"

        response = self._client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=GAP_KNOWLEDGE_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_message}],
        )

        first_block = response.content[0]
        if not isinstance(first_block, TextBlock):
            msg = f"Expected TextBlock, got {type(first_block).__name__}"
            raise TypeError(msg)

        return _extract_json_array(first_block.text)
