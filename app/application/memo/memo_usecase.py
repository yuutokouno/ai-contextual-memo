import logging
import os
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID

from app.domain.memo.entities.manual_edge import ManualEdge
from app.domain.memo.entities.memo import Memo
from app.domain.memo.repositories.manual_edge_repository import IManualEdgeRepository
from app.domain.memo.repositories.memo_repository import IMemoRepository
from app.domain.memo.services.ai_client import IAIClient, SearchResult
from app.domain.memo.services.embedding_client import IEmbeddingClient
from app.domain.memo.services.similarity import cosine_similarity
from app.domain.tag.repositories.tag_repository import ITagRepository

logger = logging.getLogger(__name__)

# Sentinel to distinguish "folder_id not provided" from "folder_id = None (unset)"
_UNSET = object()
_MAX_LABEL_LENGTH = 30


@dataclass
class GraphNode:
    id: str
    label: str
    content: str
    created_at: datetime
    tags: list[str] = field(default_factory=list)
    color: str | None = None


@dataclass
class GraphEdge:
    source: str
    target: str
    similarity: float
    is_manual: bool = False


@dataclass
class GraphData:
    nodes: list[GraphNode] = field(default_factory=list)
    edges: list[GraphEdge] = field(default_factory=list)


@dataclass
class Position3D:
    x: float
    y: float
    z: float


@dataclass
class Graph3DNode:
    id: str
    label: str
    content: str
    created_at: datetime
    position: Position3D
    tags: list[str] = field(default_factory=list)
    color: str | None = None


@dataclass
class Graph3DData:
    nodes: list[Graph3DNode] = field(default_factory=list)
    edges: list[GraphEdge] = field(default_factory=list)


class MemoUsecase:
    """Application service for memo operations."""

    def __init__(
        self,
        repository: IMemoRepository,
        ai_client: IAIClient,
        embedding_client: IEmbeddingClient | None = None,
        tag_repository: ITagRepository | None = None,
        manual_edge_repository: IManualEdgeRepository | None = None,
    ) -> None:
        self._repository = repository
        self._ai_client = ai_client
        self._embedding_client = embedding_client
        self._tag_repository = tag_repository
        self._manual_edge_repository = manual_edge_repository

    def _fetch_existing_tag_names(self) -> list[str] | None:
        """Fetch all tag names from the tag repository, if available."""
        if self._tag_repository is None:
            return None
        tags = self._tag_repository.get_all()
        if not tags:
            return None
        return [tag.name for tag in tags]

    def create_memo(self, content: str) -> Memo:
        memo = Memo(content=content)

        if self._embedding_client is not None:
            memo.embedding = self._embedding_client.embed(content)

        self._repository.save(memo)
        logger.info("Memo created: id=%s", memo.id)
        return memo

    def get_all_memos(self) -> list[Memo]:
        return self._repository.get_all()

    def get_memo_by_id(self, memo_id: UUID) -> Memo | None:
        return self._repository.get_by_id(memo_id)

    def update_memo(
        self,
        memo_id: UUID,
        content: str | None = None,
        folder_id: UUID | None | object = _UNSET,
        tags: list[str] | None = None,
        color: str | None | object = _UNSET,
    ) -> Memo | None:
        memo = self._repository.get_by_id(memo_id)
        if memo is None:
            return None

        # Update folder_id if explicitly provided (including None to unset)
        if folder_id is not _UNSET:
            memo.folder_id = folder_id  # type: ignore[assignment]

        # Update color if explicitly provided (including None to unset)
        if color is not _UNSET:
            memo.color = color  # type: ignore[assignment]

        # Update tags directly without re-analysis
        if tags is not None:
            memo.tags = tags

        # Recalculate embedding when content changes (AI analysis is on-demand)
        if content is not None:
            memo.content = content
            if self._embedding_client is not None:
                memo.embedding = self._embedding_client.embed(content)

        self._repository.save(memo)
        logger.info("Memo updated: id=%s", memo.id)
        return memo

    def delete_memo(self, memo_id: UUID) -> bool:
        deleted = self._repository.delete(memo_id)
        if deleted:
            logger.info("Memo deleted: id=%s", memo_id)
        return deleted

    def analyze_memo(self, memo_id: UUID) -> Memo | None:
        """Trigger AI analysis (summary + tags) for a specific memo."""
        memo = self._repository.get_by_id(memo_id)
        if memo is None:
            return None

        existing_tags = self._fetch_existing_tag_names()
        analysis = self._ai_client.analyze_memo(
            memo.content, existing_tags=existing_tags
        )
        memo.summary = analysis.summary
        memo.tags = analysis.tags
        self._repository.save(memo)
        logger.info("Memo analyzed: id=%s", memo.id)
        return memo

    def search_memos(self, query: str) -> SearchResult:
        if self._embedding_client is not None:
            query_embedding = self._embedding_client.embed(query)
            relevant_memos = self._repository.search_by_vector(query_embedding, limit=5)
        else:
            relevant_memos = self._repository.get_all()

        return self._ai_client.search_memos(query, relevant_memos)

    def add_manual_edge(self, source_id: UUID, target_id: UUID) -> ManualEdge:
        """Create a manual edge between two memos."""
        if self._manual_edge_repository is None:
            msg = "Manual edge repository is not configured"
            raise RuntimeError(msg)

        edge = ManualEdge(source_id=source_id, target_id=target_id)
        self._manual_edge_repository.save(edge)
        logger.info("Manual edge created: %s <-> %s", source_id, target_id)
        return edge

    def remove_manual_edge(self, source_id: UUID, target_id: UUID) -> bool:
        """Delete a manual edge between two memos."""
        if self._manual_edge_repository is None:
            msg = "Manual edge repository is not configured"
            raise RuntimeError(msg)

        deleted = self._manual_edge_repository.delete(source_id, target_id)
        if deleted:
            logger.info("Manual edge deleted: %s <-> %s", source_id, target_id)
        return deleted

    def get_manual_edges(self) -> list[ManualEdge]:
        """Return all manual edges."""
        if self._manual_edge_repository is None:
            return []
        return self._manual_edge_repository.get_all()

    def _build_manual_graph_edges(
        self, node_ids: set[str] | None = None
    ) -> list[GraphEdge]:
        """Convert manual edges to GraphEdge format for merging.

        If *node_ids* is provided, only edges where both endpoints
        belong to the set are returned (folder filtering).
        """
        manual_edges = self.get_manual_edges()
        result = [
            GraphEdge(
                source=str(edge.source_id),
                target=str(edge.target_id),
                similarity=1.0,
                is_manual=True,
            )
            for edge in manual_edges
        ]
        if node_ids is not None:
            result = [
                e for e in result if e.source in node_ids and e.target in node_ids
            ]
        return result

    def _merge_edges(
        self, computed_edges: list[GraphEdge], manual_edges: list[GraphEdge]
    ) -> list[GraphEdge]:
        """Merge computed and manual edges, avoiding duplicates."""
        existing_pairs: set[tuple[str, str]] = set()
        for edge in computed_edges:
            pair = tuple(sorted([edge.source, edge.target]))
            existing_pairs.add((pair[0], pair[1]))

        merged = list(computed_edges)
        for edge in manual_edges:
            pair = tuple(sorted([edge.source, edge.target]))
            if (pair[0], pair[1]) not in existing_pairs:
                merged.append(edge)
                existing_pairs.add((pair[0], pair[1]))

        return merged

    @staticmethod
    def _filter_by_folder(memos: list[Memo], folder_id: str | None) -> list[Memo]:
        """Filter memos by folder.

        * ``None`` → no filter (all memos)
        * ``"__uncategorized__"`` → memos without a folder
        * UUID string → memos belonging to that folder
        """
        if folder_id is None:
            return memos
        if folder_id == "__uncategorized__":
            return [m for m in memos if m.folder_id is None]
        target = UUID(folder_id)
        return [m for m in memos if m.folder_id == target]

    def _get_threshold(self, threshold: float | None) -> float:
        if threshold is not None:
            return threshold
        return float(os.environ.get("GRAPH_SIMILARITY_THRESHOLD", "0.7"))

    @staticmethod
    def _compute_edges(
        memos: list[Memo],
        threshold: float,
    ) -> list[GraphEdge]:
        edges: list[GraphEdge] = []
        for i, memo_a in enumerate(memos):
            for memo_b in memos[i + 1 :]:
                assert memo_a.embedding is not None  # noqa: S101
                assert memo_b.embedding is not None  # noqa: S101
                sim = cosine_similarity(memo_a.embedding, memo_b.embedding)
                if sim >= threshold:
                    edges.append(
                        GraphEdge(
                            source=str(memo_a.id),
                            target=str(memo_b.id),
                            similarity=round(sim, 4),
                        )
                    )
        return edges

    def get_graph_data(
        self,
        threshold: float | None = None,
        folder_id: str | None = None,
    ) -> GraphData:
        resolved_threshold = self._get_threshold(threshold)

        all_memos = self._filter_by_folder(self._repository.get_all(), folder_id)
        memos_with_embedding = [m for m in all_memos if m.embedding is not None]

        nodes = [
            GraphNode(
                id=str(m.id),
                label=m.summary if m.summary else m.content[:_MAX_LABEL_LENGTH],
                content=m.content,
                created_at=m.created_at,
                tags=m.tags,
                color=m.color,
            )
            for m in memos_with_embedding
        ]

        node_ids = {n.id for n in nodes}
        computed_edges = self._compute_edges(memos_with_embedding, resolved_threshold)
        manual_edges = self._build_manual_graph_edges(node_ids)
        edges = self._merge_edges(computed_edges, manual_edges)
        return GraphData(nodes=nodes, edges=edges)

    def get_graph_3d_custom_axes(
        self,
        x_axis: str,
        y_axis: str,
        z_axis: str,
        threshold: float | None = None,
        folder_id: str | None = None,
    ) -> Graph3DData:
        """Generate 3D graph with custom tag-based axes."""
        resolved_threshold = self._get_threshold(threshold)

        all_memos = self._filter_by_folder(self._repository.get_all(), folder_id)
        memos_with_embedding = [m for m in all_memos if m.embedding is not None]

        if not memos_with_embedding:
            return Graph3DData()

        x_emb = self._compute_axis_embedding(memos_with_embedding, x_axis)
        y_emb = self._compute_axis_embedding(memos_with_embedding, y_axis)
        z_emb = self._compute_axis_embedding(memos_with_embedding, z_axis)

        if x_emb is None or y_emb is None or z_emb is None:
            return Graph3DData()

        nodes = [
            Graph3DNode(
                id=str(m.id),
                label=m.summary if m.summary else m.content[:_MAX_LABEL_LENGTH],
                content=m.content,
                created_at=m.created_at,
                tags=m.tags,
                color=m.color,
                position=Position3D(
                    x=cosine_similarity(m.embedding, x_emb) * 40 - 20,
                    y=cosine_similarity(m.embedding, y_emb) * 40 - 20,
                    z=cosine_similarity(m.embedding, z_emb) * 40 - 20,
                ),
            )
            for m in memos_with_embedding
            if m.embedding is not None
        ]

        node_ids = {n.id for n in nodes}
        computed_edges = self._compute_edges(memos_with_embedding, resolved_threshold)
        manual_edges = self._build_manual_graph_edges(node_ids)
        edges = self._merge_edges(computed_edges, manual_edges)
        return Graph3DData(nodes=nodes, edges=edges)

    @staticmethod
    def _compute_axis_embedding(
        memos: list[Memo], tag_name: str
    ) -> list[float] | None:
        """Average embedding of all memos tagged with the given tag."""
        tagged_memos = [
            m for m in memos if tag_name in m.tags and m.embedding is not None
        ]
        if not tagged_memos:
            return None

        dim = len(tagged_memos[0].embedding)  # type: ignore[arg-type]
        avg = [0.0] * dim
        for m in tagged_memos:
            for i in range(dim):
                avg[i] += m.embedding[i]  # type: ignore[index]
        for i in range(dim):
            avg[i] /= len(tagged_memos)
        return avg

    def get_graph_3d_data(
        self,
        reduce_fn: Callable[[list[list[float]]], list[dict[str, float]]],
        threshold: float | None = None,
        folder_id: str | None = None,
    ) -> Graph3DData:
        resolved_threshold = self._get_threshold(threshold)

        all_memos = self._filter_by_folder(self._repository.get_all(), folder_id)
        memos_with_embedding = [m for m in all_memos if m.embedding is not None]

        if not memos_with_embedding:
            return Graph3DData()

        embeddings = [m.embedding for m in memos_with_embedding]
        positions = reduce_fn([e for e in embeddings if e is not None])

        nodes = [
            Graph3DNode(
                id=str(m.id),
                label=m.summary if m.summary else m.content[:_MAX_LABEL_LENGTH],
                content=m.content,
                created_at=m.created_at,
                tags=m.tags,
                color=m.color,
                position=Position3D(
                    x=pos["x"],
                    y=pos["y"],
                    z=pos["z"],
                ),
            )
            for m, pos in zip(memos_with_embedding, positions, strict=True)
        ]

        node_ids = {n.id for n in nodes}
        computed_edges = self._compute_edges(memos_with_embedding, resolved_threshold)
        manual_edges = self._build_manual_graph_edges(node_ids)
        edges = self._merge_edges(computed_edges, manual_edges)
        return Graph3DData(nodes=nodes, edges=edges)
