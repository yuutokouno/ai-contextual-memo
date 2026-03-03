import { X, Lightbulb, Loader2 } from "lucide-react";
import type { GapResult, GapSuggestion, GraphNode } from "@/entities/graph";

type GapSuggestionsPanelProps = {
  gaps: GapResult[];
  allNodes: GraphNode[];
  isApproving: boolean;
  onClose: () => void;
  onApprove: (suggestion: GapSuggestion) => void;
  onDismiss: (gapIndex: number, suggestionIndex: number) => void;
};

function getNodeLabel(nodeId: string, allNodes: GraphNode[]): string {
  const node = allNodes.find((n) => n.id === nodeId);
  if (!node) return nodeId.slice(0, 8);
  return node.tags.length > 0 ? node.tags[0] : node.label;
}

function getSimilarityLabel(similarity: number): string {
  if (similarity >= 0.6) return "普通";
  if (similarity >= 0.4) return "弱い";
  return "非常に弱い";
}

export const GapSuggestionsPanel = ({
  gaps,
  allNodes,
  isApproving,
  onClose,
  onApprove,
  onDismiss,
}: GapSuggestionsPanelProps) => {
  const hasAnySuggestion = gaps.some((gap) => gap.suggestions.length > 0);

  return (
    <div className="absolute left-0 top-0 h-full w-80 border-r border-white/10 bg-[#0f172a]/95 backdrop-blur-xl overflow-y-auto animate-slide-in z-20">
      <div className="p-5">
        {/* Header */}
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-sm font-semibold text-white">
              ギャップ検出結果
            </h3>
            <p className="text-[10px] text-white/30 mt-0.5">
              AIによる提案です。参考情報としてご利用ください。
            </p>
          </div>
          <button
            onClick={onClose}
            className="text-white/30 hover:text-white/60 transition-colors cursor-pointer"
          >
            <X size={16} />
          </button>
        </div>

        {/* Empty state */}
        {(!hasAnySuggestion || gaps.length === 0) && (
          <div className="flex flex-col items-center justify-center py-12 text-white/20">
            <Lightbulb size={32} strokeWidth={1} />
            <p className="mt-3 text-sm text-center">
              ギャップが検出されませんでした
            </p>
          </div>
        )}

        {/* Gap results */}
        {hasAnySuggestion && (
          <div className="space-y-4">
            {gaps.map((gap, gapIndex) => {
              if (gap.suggestions.length === 0) return null;

              const sourceLabel = getNodeLabel(gap.source_id, allNodes);
              const targetLabel = getNodeLabel(gap.target_id, allNodes);
              const similarityLabel = getSimilarityLabel(gap.similarity);

              return (
                <div key={`${gap.source_id}-${gap.target_id}`}>
                  {/* Gap header */}
                  <div className="mb-2">
                    <p className="text-xs font-medium text-white/60">
                      ギャップ {gapIndex + 1}
                    </p>
                    <p className="text-xs text-white/40 mt-0.5">
                      <span className="text-amber-300/80">{sourceLabel}</span>
                      {" "}
                      <span className="text-white/20">{"<->"}</span>
                      {" "}
                      <span className="text-amber-300/80">{targetLabel}</span>
                      {"  "}
                      <span className="text-white/30">
                        (関連: {similarityLabel}, {gap.similarity.toFixed(2)})
                      </span>
                    </p>
                  </div>

                  {/* Suggestions */}
                  <div className="space-y-2">
                    {gap.suggestions.map((suggestion, suggestionIndex) => (
                      <div
                        key={`${gapIndex}-${suggestionIndex}`}
                        className="rounded-lg bg-white/5 p-3 space-y-2"
                      >
                        <div className="flex items-start gap-2">
                          <Lightbulb
                            size={14}
                            className="text-amber-400/70 mt-0.5 shrink-0"
                          />
                          <div className="min-w-0 flex-1">
                            <p className="text-sm font-medium text-white/80">
                              {suggestion.title}
                            </p>
                            <p className="text-xs text-white/50 mt-1 leading-relaxed">
                              {suggestion.description}
                            </p>
                          </div>
                        </div>

                        <div className="flex items-center gap-2 pt-1">
                          <button
                            onClick={() => onApprove(suggestion)}
                            disabled={isApproving}
                            className="inline-flex items-center gap-1 rounded-md bg-green-600/80 px-3 py-1 text-xs text-white hover:bg-green-600 transition-colors cursor-pointer disabled:opacity-50"
                          >
                            {isApproving && (
                              <Loader2 size={10} className="animate-spin" />
                            )}
                            承認
                          </button>
                          <button
                            onClick={() => onDismiss(gapIndex, suggestionIndex)}
                            disabled={isApproving}
                            className="rounded-md px-3 py-1 text-xs text-white/30 hover:text-white/50 transition-colors cursor-pointer disabled:opacity-50"
                          >
                            却下
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};
