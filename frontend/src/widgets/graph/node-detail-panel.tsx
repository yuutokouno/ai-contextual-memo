import { useMemo, useState } from "react";
import { X, Tag, Clock, Share2, Pencil, Trash2, Loader2, Sparkles, Link, ExternalLink } from "lucide-react";
import type { GraphNode, GraphEdge } from "@/entities/graph";
import { getEdgeStrength } from "@/shared/lib";
import { useUpdateMemo } from "@/features/memo/update-memo";
import { useDeleteMemo } from "@/features/memo/delete-memo";
import { useAnalyzeMemo } from "@/features/memo/analyze-memo";
import { Palette } from "lucide-react";

const COLOR_PALETTE = [
  "#60a5fa", "#c084fc", "#4ade80", "#fbbf24",
  "#fb7185", "#f97316", "#06b6d4", "#6366f1",
];

type RelatedNode = {
  node: GraphNode;
  similarity: number;
};

type NodeDetailPanelProps = {
  node: GraphNode;
  edges: GraphEdge[];
  allNodes: GraphNode[];
  onClose: () => void;
  onNodeFocus: (nodeId: string) => void;
  onStartConnection?: (nodeId: string) => void;
  onNavigateToMemo?: (memoId: string) => void;
};

export const NodeDetailPanel = ({
  node,
  edges,
  allNodes,
  onClose,
  onNodeFocus,
  onStartConnection,
  onNavigateToMemo,
}: NodeDetailPanelProps) => {
  const [isEditing, setIsEditing] = useState(false);
  const [editContent, setEditContent] = useState(node.content);
  const [isConfirmingDelete, setIsConfirmingDelete] = useState(false);

  const updateMemo = useUpdateMemo();
  const deleteMemo = useDeleteMemo();
  const analyzeMemo = useAnalyzeMemo();

  const relatedNodes = useMemo(() => {
    const related: RelatedNode[] = [];
    for (const edge of edges) {
      let targetId: string | null = null;
      if (edge.source === node.id) targetId = edge.target;
      if (edge.target === node.id) targetId = edge.source;
      if (targetId) {
        const targetNode = allNodes.find((n) => n.id === targetId);
        if (targetNode) {
          related.push({ node: targetNode, similarity: edge.similarity });
        }
      }
    }
    return related.sort((a, b) => b.similarity - a.similarity);
  }, [node.id, edges, allNodes]);

  const handleEditStart = () => {
    setEditContent(node.content);
    setIsEditing(true);
    setIsConfirmingDelete(false);
  };

  const handleEditCancel = () => {
    setIsEditing(false);
    setEditContent(node.content);
  };

  const handleSave = () => {
    if (editContent.trim() === "") return;
    updateMemo.mutate(
      { id: node.id, content: editContent },
      {
        onSuccess: () => {
          setIsEditing(false);
        },
      },
    );
  };

  const handleDeleteClick = () => {
    setIsConfirmingDelete(true);
    setIsEditing(false);
  };

  const handleDeleteConfirm = () => {
    deleteMemo.mutate(node.id, {
      onSuccess: () => {
        onClose();
      },
    });
  };

  const handleDeleteCancel = () => {
    setIsConfirmingDelete(false);
  };

  return (
    <div className="absolute right-0 top-0 h-full w-80 border-l border-white/10 bg-[#0f172a]/95 backdrop-blur-xl overflow-y-auto animate-slide-in">
      <div className="p-5">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <h3 className="text-sm font-semibold text-white">Memo Detail</h3>
            {!isEditing && !isConfirmingDelete && (
              <>
                <button
                  onClick={handleEditStart}
                  className="text-white/40 hover:text-white/70 transition-colors cursor-pointer"
                  title="編集"
                >
                  <Pencil size={14} />
                </button>
                <button
                  onClick={handleDeleteClick}
                  className="text-red-400/50 hover:text-red-400 transition-colors cursor-pointer"
                  title="削除"
                >
                  <Trash2 size={14} />
                </button>
              </>
            )}
          </div>
          <button
            onClick={onClose}
            className="text-white/30 hover:text-white/60 transition-colors cursor-pointer"
          >
            <X size={16} />
          </button>
        </div>

        <div className="space-y-4">
          {isConfirmingDelete && (
            <div className="rounded-lg border border-red-500/30 bg-red-500/10 p-3 space-y-2">
              <p className="text-sm text-white/80">
                このメモを削除しますか？
              </p>
              <p className="text-xs text-white/40">
                この操作は元に戻せません。
              </p>
              <div className="flex items-center gap-2 pt-1">
                <button
                  onClick={handleDeleteConfirm}
                  disabled={deleteMemo.isPending}
                  className="inline-flex items-center gap-1.5 rounded-md bg-red-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-red-700 transition-colors cursor-pointer disabled:opacity-50"
                >
                  {deleteMemo.isPending && (
                    <Loader2 size={12} className="animate-spin" />
                  )}
                  削除する
                </button>
                <button
                  onClick={handleDeleteCancel}
                  disabled={deleteMemo.isPending}
                  className="rounded-md px-3 py-1.5 text-xs text-white/40 hover:text-white/70 transition-colors cursor-pointer disabled:opacity-50"
                >
                  キャンセル
                </button>
              </div>
            </div>
          )}

          <div>
            <p className="text-xs text-white/40 mb-1">Content</p>
            {isEditing ? (
              <div className="space-y-2">
                <textarea
                  value={editContent}
                  onChange={(e) => setEditContent(e.target.value)}
                  rows={6}
                  className="w-full rounded-lg border border-white/10 bg-white/5 p-3 text-sm text-white/80 leading-relaxed resize-y focus:outline-none focus:border-indigo-500/50"
                />
                <div className="flex items-center gap-2">
                  <button
                    onClick={handleSave}
                    disabled={
                      updateMemo.isPending || editContent.trim() === ""
                    }
                    className="inline-flex items-center gap-1.5 rounded-md bg-indigo-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-indigo-700 transition-colors cursor-pointer disabled:opacity-50"
                  >
                    {updateMemo.isPending && (
                      <Loader2 size={12} className="animate-spin" />
                    )}
                    保存
                  </button>
                  <button
                    onClick={handleEditCancel}
                    disabled={updateMemo.isPending}
                    className="rounded-md px-3 py-1.5 text-xs text-white/40 hover:text-white/70 transition-colors cursor-pointer disabled:opacity-50"
                  >
                    キャンセル
                  </button>
                </div>
              </div>
            ) : (
              <p className="text-sm text-white/80 leading-relaxed whitespace-pre-wrap break-words">
                {node.content}
              </p>
            )}
          </div>

          {node.tags.length > 0 && (
            <div>
              <p className="text-xs text-white/40 mb-1.5">Tags</p>
              <div className="flex flex-wrap gap-1.5">
                {node.tags.map((tag) => (
                  <span
                    key={tag}
                    className="inline-flex items-center gap-1 rounded-full bg-indigo-500/15 px-2.5 py-0.5 text-xs text-indigo-300"
                  >
                    <Tag size={10} />
                    {tag}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* AI Analysis button */}
          <div>
            <button
              onClick={() => analyzeMemo.mutate(node.id)}
              disabled={analyzeMemo.isPending}
              className={`flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs transition-colors cursor-pointer disabled:opacity-50 ${
                node.tags.length > 0
                  ? "text-white/40 hover:text-white/70 hover:bg-white/5"
                  : "bg-indigo-600/20 text-indigo-300 hover:bg-indigo-600/30 border border-indigo-500/20"
              }`}
            >
              {analyzeMemo.isPending ? (
                <Loader2 size={12} className="animate-spin" />
              ) : (
                <Sparkles size={12} />
              )}
              {node.tags.length > 0 ? "再解析" : "AI 解析"}
            </button>
          </div>

          {/* Color picker */}
          <div>
            <p className="text-xs text-white/40 mb-1.5 flex items-center gap-1">
              <Palette size={10} />
              Color
            </p>
            <div className="flex flex-wrap gap-1.5">
              {COLOR_PALETTE.map((c) => (
                <button
                  key={c}
                  onClick={() => updateMemo.mutate({ id: node.id, color: c })}
                  className="w-6 h-6 rounded-full border-2 transition-transform hover:scale-110 cursor-pointer"
                  style={{
                    backgroundColor: c,
                    borderColor: node.color === c ? "white" : "transparent",
                  }}
                />
              ))}
              {node.color && (
                <button
                  onClick={() => updateMemo.mutate({ id: node.id, color: null })}
                  className="flex items-center justify-center w-6 h-6 rounded-full border border-white/20 text-white/40 hover:text-white/70 hover:border-white/40 transition-colors cursor-pointer text-xs"
                  title="色をリセット"
                >
                  <X size={10} />
                </button>
              )}
            </div>
          </div>

          {/* Action buttons */}
          <div className="flex flex-wrap gap-2">
            {onStartConnection && (
              <button
                onClick={() => {
                  onStartConnection(node.id);
                  onClose();
                }}
                className="flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs text-amber-300/70 hover:text-amber-300 hover:bg-amber-500/10 transition-colors cursor-pointer"
              >
                <Link size={12} />
                手動接続を開始
              </button>
            )}
            {onNavigateToMemo && (
              <button
                onClick={() => onNavigateToMemo(node.id)}
                className="flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs text-white/40 hover:text-white/70 hover:bg-white/5 transition-colors cursor-pointer"
              >
                <ExternalLink size={12} />
                メモ一覧で表示
              </button>
            )}
          </div>

          <div className="flex items-center gap-1.5 text-xs text-white/30">
            <Clock size={12} />
            <span>
              {new Date(node.created_at).toLocaleString("ja-JP")}
            </span>
          </div>

          {relatedNodes.length > 0 && (
            <div>
              <p className="text-xs text-white/40 mb-2 flex items-center gap-1">
                <Share2 size={10} />
                Related Nodes ({relatedNodes.length})
              </p>
              <div className="space-y-1.5">
                {relatedNodes.map(({ node: related, similarity }) => (
                  <button
                    key={related.id}
                    onClick={() => onNodeFocus(related.id)}
                    className="flex items-center gap-2 w-full text-left rounded-lg px-3 py-2 bg-white/5 hover:bg-white/10 transition-colors cursor-pointer"
                  >
                    <div className="flex-1 min-w-0">
                      <p className="text-xs text-white/70 truncate">
                        {related.tags.length > 0
                          ? related.tags.slice(0, 2).join(" / ")
                          : related.label}
                      </p>
                    </div>
                    <span className={`text-[10px] tabular-nums shrink-0 ${
                      getEdgeStrength(similarity) === "強い" ? "text-indigo-300" :
                      getEdgeStrength(similarity) === "普通" ? "text-white/50" :
                      "text-white/25"
                    }`}>
                      関連: {getEdgeStrength(similarity)}
                    </span>
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
