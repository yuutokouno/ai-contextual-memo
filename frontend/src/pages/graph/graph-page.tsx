import { useState, useCallback, useMemo } from "react";
import { Loader2, FileText, Plus, Link, Unlink, Sparkles } from "lucide-react";
import {
  useGraphData,
  useGraph3DData,
  useCustomAxesGraph,
  useAddManualEdge,
  useRemoveManualEdge,
  useGapDetection,
} from "@/features/graph";
import { useCreateMemo } from "@/features/memo/create-memo";
import { useTagList } from "@/features/tag";
import {
  GraphViewer,
  Graph3DViewer,
  NodeDetailPanel,
  ViewToggle,
  AxisSelector,
  CreateMemoDialog,
  GapSuggestionsPanel,
  NodeHoverPreview,
} from "@/widgets/graph";
import { FolderTreeSidebar } from "@/widgets/folder/folder-tree";
import type { GraphNode, Graph3DNode, GapResult, GapSuggestion } from "@/entities/graph";

type ViewMode = "2d" | "3d";

type CustomAxesState = {
  x: string | null;
  y: string | null;
  z: string | null;
};

type GraphPageProps = {
  onNavigateToMemo?: (memoId: string) => void;
};

export const GraphPage = ({ onNavigateToMemo }: GraphPageProps) => {
  const [viewMode, setViewMode] = useState<ViewMode>("2d");
  const [selectedFolderId, setSelectedFolderId] = useState<string | null>(null);
  const { data: graphData, isLoading: isLoading2D } = useGraphData(selectedFolderId);
  const { data: graph3DData, isLoading: isLoading3D } = useGraph3DData(selectedFolderId);
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);
  const [pendingConnectionNodeId, setPendingConnectionNodeId] = useState<
    string | null
  >(null);
  const addManualEdge = useAddManualEdge();
  const removeManualEdge = useRemoveManualEdge();
  const [customAxes, setCustomAxes] = useState<CustomAxesState>({
    x: null,
    y: null,
    z: null,
  });

  const { data: tags } = useTagList();

  // Hover preview
  const [hoverInfo, setHoverInfo] = useState<{
    nodeId: string;
    position: { x: number; y: number };
  } | null>(null);

  // Gap detection — requires a selected edge (2 node IDs)
  const gapDetection = useGapDetection();
  const createMemo = useCreateMemo();
  const [gapResults, setGapResults] = useState<GapResult[] | null>(null);
  const isGapPanelOpen = gapResults !== null;
  const [selectedEdge, setSelectedEdge] = useState<{
    sourceId: string;
    targetId: string;
  } | null>(null);

  const handleGapDetect = useCallback(() => {
    if (!selectedEdge) return;
    gapDetection.mutate(
      { sourceId: selectedEdge.sourceId, targetId: selectedEdge.targetId },
      {
        onSuccess: (data) => {
          setGapResults(data.gaps);
        },
      },
    );
  }, [gapDetection, selectedEdge]);

  const handleGapPanelClose = useCallback(() => {
    setGapResults(null);
  }, []);

  const handleGapApprove = useCallback(
    (suggestion: GapSuggestion) => {
      const content = `${suggestion.title}\n\n${suggestion.description}`;
      createMemo.mutate(content, {
        onSuccess: () => {
          // Remove the approved suggestion from local state
          setGapResults((prev) => {
            if (!prev) return null;
            const updated = prev
              .map((gap) => ({
                ...gap,
                suggestions: gap.suggestions.filter(
                  (s) =>
                    s.title !== suggestion.title ||
                    s.description !== suggestion.description,
                ),
              }))
              .filter((gap) => gap.suggestions.length > 0);
            return updated.length > 0 ? updated : null;
          });
        },
      });
    },
    [createMemo],
  );

  const handleGapDismiss = useCallback(
    (gapIndex: number, suggestionIndex: number) => {
      setGapResults((prev) => {
        if (!prev) return null;
        const updated = prev
          .map((gap, gi) => {
            if (gi !== gapIndex) return gap;
            return {
              ...gap,
              suggestions: gap.suggestions.filter(
                (_, si) => si !== suggestionIndex,
              ),
            };
          })
          .filter((gap) => gap.suggestions.length > 0);
        return updated.length > 0 ? updated : null;
      });
    },
    [],
  );

  // Build custom axes params — only when all 3 are set
  const customAxesParams = useMemo(() => {
    if (customAxes.x && customAxes.y && customAxes.z) {
      return {
        xAxis: customAxes.x,
        yAxis: customAxes.y,
        zAxis: customAxes.z,
      };
    }
    return null;
  }, [customAxes]);

  const { data: customGraph3DData, isLoading: isLoadingCustom } =
    useCustomAxesGraph(customAxesParams, selectedFolderId);

  // Determine which 3D data to display
  const active3DData = customAxesParams ? customGraph3DData : graph3DData;
  const isLoading3DActive = customAxesParams ? isLoadingCustom : isLoading3D;

  const isLoading = viewMode === "2d" ? isLoading2D : isLoading3DActive;
  const hasData =
    viewMode === "2d"
      ? graphData && graphData.nodes.length > 0
      : active3DData && active3DData.nodes.length > 0;

  // Convert 3D nodes to GraphNode for NodeDetailPanel
  const panelNodes: GraphNode[] = useMemo(() => {
    if (viewMode === "2d" && graphData) return graphData.nodes;
    if (viewMode === "3d" && active3DData) {
      return active3DData.nodes.map((n: Graph3DNode) => ({
        id: n.id,
        label: n.label,
        content: n.content,
        tags: n.tags,
        color: n.color,
        created_at: n.created_at,
      }));
    }
    return [];
  }, [viewMode, graphData, active3DData]);

  const panelEdges = useMemo(() => {
    if (viewMode === "2d" && graphData) return graphData.edges;
    if (viewMode === "3d" && active3DData) return active3DData.edges;
    return [];
  }, [viewMode, graphData, active3DData]);

  const selectedNode =
    panelNodes.find((n) => n.id === selectedNodeId) ?? null;

  const hoveredNode = useMemo(() => {
    if (!hoverInfo) return null;
    return panelNodes.find((n) => n.id === hoverInfo.nodeId) ?? null;
  }, [hoverInfo, panelNodes]);

  const handleNodeSelect = useCallback((nodeId: string) => {
    setSelectedNodeId((prev) => (prev === nodeId ? null : nodeId));
  }, []);

  const handlePaneClick = useCallback(() => {
    setSelectedNodeId(null);
    setPendingConnectionNodeId(null);
    setSelectedEdge(null);
  }, []);

  const handleEdgeClick = useCallback(
    (sourceId: string, targetId: string) => {
      setSelectedEdge({ sourceId, targetId });
    },
    [],
  );

  const handleStartConnection = useCallback((nodeId: string) => {
    setPendingConnectionNodeId(nodeId);
    setSelectedNodeId(null);
  }, []);

  const handleShiftClick = useCallback(
    (nodeId: string) => {
      if (pendingConnectionNodeId === null) {
        // First Shift+Click: set as pending
        setPendingConnectionNodeId(nodeId);
      } else if (pendingConnectionNodeId === nodeId) {
        // Clicked same node: cancel
        setPendingConnectionNodeId(null);
      } else {
        // Second Shift+Click on different node: show connect/disconnect
        setSelectedNodeId(null);
        // Store both for the floating panel to use
        setPendingConnectionNodeId((prev) => prev);
        setSecondNodeId(nodeId);
      }
    },
    [pendingConnectionNodeId],
  );

  const [secondNodeId, setSecondNodeId] = useState<string | null>(null);

  // Check if these two nodes already have a manual edge
  const hasManualEdge = useMemo(() => {
    if (!pendingConnectionNodeId || !secondNodeId) return false;
    const currentEdges =
      viewMode === "2d" ? graphData?.edges : active3DData?.edges;
    if (!currentEdges) return false;
    return currentEdges.some(
      (e) =>
        e.is_manual &&
        ((e.source === pendingConnectionNodeId &&
          e.target === secondNodeId) ||
          (e.source === secondNodeId &&
            e.target === pendingConnectionNodeId)),
    );
  }, [
    pendingConnectionNodeId,
    secondNodeId,
    viewMode,
    graphData,
    active3DData,
  ]);

  const handleConnect = useCallback(() => {
    if (!pendingConnectionNodeId || !secondNodeId) return;
    addManualEdge.mutate({
      sourceId: pendingConnectionNodeId,
      targetId: secondNodeId,
    });
    setPendingConnectionNodeId(null);
    setSecondNodeId(null);
  }, [pendingConnectionNodeId, secondNodeId, addManualEdge]);

  const handleDisconnect = useCallback(() => {
    if (!pendingConnectionNodeId || !secondNodeId) return;
    removeManualEdge.mutate({
      sourceId: pendingConnectionNodeId,
      targetId: secondNodeId,
    });
    setPendingConnectionNodeId(null);
    setSecondNodeId(null);
  }, [pendingConnectionNodeId, secondNodeId, removeManualEdge]);

  const handleCancelConnection = useCallback(() => {
    setPendingConnectionNodeId(null);
    setSecondNodeId(null);
  }, []);

  // Get node labels for the connection panel
  const pendingNodeLabel = useMemo(() => {
    if (!pendingConnectionNodeId) return "";
    const node = panelNodes.find((n) => n.id === pendingConnectionNodeId);
    return node
      ? node.tags.length > 0
        ? node.tags[0]
        : node.label
      : "";
  }, [pendingConnectionNodeId, panelNodes]);

  const secondNodeLabel = useMemo(() => {
    if (!secondNodeId) return "";
    const node = panelNodes.find((n) => n.id === secondNodeId);
    return node
      ? node.tags.length > 0
        ? node.tags[0]
        : node.label
      : "";
  }, [secondNodeId, panelNodes]);

  const handleAxesChange = useCallback(
    (x: string | null, y: string | null, z: string | null) => {
      setCustomAxes({ x, y, z });
    },
    [],
  );

  // Build axis labels for 3D scene when custom axes are fully set
  const axisLabels = useMemo(() => {
    if (customAxes.x && customAxes.y && customAxes.z) {
      return { x: customAxes.x, y: customAxes.y, z: customAxes.z };
    }
    return null;
  }, [customAxes]);

  const tagNames = useMemo(() => {
    if (!tags) return [];
    return tags.map((t) => t.name);
  }, [tags]);

  if (isLoading) {
    return (
      <div className="flex h-full">
        <FolderTreeSidebar
          selectedFolderId={selectedFolderId}
          onSelectFolder={setSelectedFolderId}
        />
        <div className="flex flex-1 items-center justify-center">
          <Loader2 size={24} className="text-white/30 animate-spin" />
        </div>
      </div>
    );
  }

  if (!hasData) {
    return (
      <div className="flex h-full">
        <FolderTreeSidebar
          selectedFolderId={selectedFolderId}
          onSelectFolder={setSelectedFolderId}
        />
        <div className="flex flex-1 flex-col items-center justify-center text-white/20">
          <FileText size={48} strokeWidth={1} />
          <p className="mt-4 text-sm">
            メモを追加してナレッジグラフを構築しましょう
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex h-full">
      <FolderTreeSidebar
        selectedFolderId={selectedFolderId}
        onSelectFolder={setSelectedFolderId}
      />
      <div className="relative flex-1">
      {/* Top toolbar */}
      <div className="absolute top-3 left-3 z-10 flex items-center gap-2">
        <ViewToggle mode={viewMode} onModeChange={setViewMode} />
        <button
          onClick={handleGapDetect}
          disabled={gapDetection.isPending || !selectedEdge}
          title={selectedEdge ? "選択中のエッジでギャップを検出" : "エッジをクリックして選択してください"}
          className="inline-flex items-center gap-1.5 rounded-lg border border-white/10 bg-[#0f172a]/80 px-3 py-1.5 text-xs font-medium text-white/70 backdrop-blur-sm hover:bg-[#0f172a] hover:text-white/90 transition-colors cursor-pointer disabled:opacity-50"
        >
          {gapDetection.isPending ? (
            <Loader2 size={14} className="animate-spin" />
          ) : (
            <Sparkles size={14} />
          )}
          {gapDetection.isPending
            ? "分析中..."
            : selectedEdge
              ? "ギャップ検出"
              : "エッジを選択"}
        </button>
      </div>

      {viewMode === "3d" && (
        <AxisSelector
          tags={tagNames}
          xAxis={customAxes.x}
          yAxis={customAxes.y}
          zAxis={customAxes.z}
          onAxesChange={handleAxesChange}
        />
      )}

      {viewMode === "2d" && graphData && (
        <GraphViewer
          graphData={graphData}
          selectedNodeId={selectedNodeId}
          onNodeSelect={handleNodeSelect}
          onPaneClick={handlePaneClick}
          pendingConnectionNodeId={pendingConnectionNodeId}
          onShiftClick={handleShiftClick}
          onNodeHover={setHoverInfo}
          onEdgeClick={handleEdgeClick}
        />
      )}

      {viewMode === "3d" && active3DData && (
        <Graph3DViewer
          graphData={active3DData}
          selectedNodeId={selectedNodeId}
          onNodeSelect={handleNodeSelect}
          onPaneClick={handlePaneClick}
          axisLabels={axisLabels}
          pendingConnectionNodeId={pendingConnectionNodeId}
          onShiftClick={handleShiftClick}
        />
      )}

      {selectedNode && (
        <NodeDetailPanel
          node={selectedNode}
          edges={panelEdges}
          allNodes={panelNodes}
          onClose={() => setSelectedNodeId(null)}
          onNodeFocus={handleNodeSelect}
          onStartConnection={handleStartConnection}
          onNavigateToMemo={onNavigateToMemo}
        />
      )}

      {/* Hover preview tooltip */}
      {hoveredNode && hoverInfo && !selectedNode && (
        <NodeHoverPreview
          node={hoveredNode}
          position={hoverInfo.position}
        />
      )}

      {/* Floating create button */}
      <button
        onClick={() => setIsCreateDialogOpen(true)}
        className="absolute bottom-4 right-4 z-10 flex h-12 w-12 items-center justify-center rounded-full bg-indigo-600 text-white shadow-lg hover:bg-indigo-700 transition-colors cursor-pointer"
        aria-label="新しいメモを作成"
      >
        <Plus size={24} />
      </button>

      <CreateMemoDialog
        isOpen={isCreateDialogOpen}
        onClose={() => setIsCreateDialogOpen(false)}
      />

      {/* Pending connection indicator */}
      {pendingConnectionNodeId && !secondNodeId && (
        <div className="absolute top-14 left-1/2 -translate-x-1/2 z-10 rounded-lg border border-amber-500/30 bg-[#0f172a]/90 px-4 py-2 text-sm text-amber-300 backdrop-blur-sm">
          <span className="font-medium">{pendingNodeLabel}</span>{" "}
          を選択中 — Shift+Click で接続先を選択
          <button
            onClick={handleCancelConnection}
            className="ml-3 text-xs text-white/40 hover:text-white/70 cursor-pointer"
          >
            キャンセル
          </button>
        </div>
      )}

      {/* Connection action panel */}
      {pendingConnectionNodeId && secondNodeId && (
        <div className="absolute top-14 left-1/2 -translate-x-1/2 z-10 rounded-lg border border-white/10 bg-[#0f172a]/95 px-4 py-3 backdrop-blur-sm">
          <p className="text-xs text-white/50 mb-2">
            <span className="text-amber-300">{pendingNodeLabel}</span>
            {" "}
            <span className="text-white/30">{"<->"}</span>
            {" "}
            <span className="text-amber-300">{secondNodeLabel}</span>
          </p>
          <div className="flex items-center gap-2">
            {!hasManualEdge && (
              <button
                onClick={handleConnect}
                disabled={addManualEdge.isPending}
                className="inline-flex items-center gap-1.5 rounded-md bg-amber-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-amber-700 transition-colors cursor-pointer disabled:opacity-50"
              >
                <Link size={12} />
                接続
              </button>
            )}
            {hasManualEdge && (
              <button
                onClick={handleDisconnect}
                disabled={removeManualEdge.isPending}
                className="inline-flex items-center gap-1.5 rounded-md bg-red-600 px-3 py-1.5 text-xs font-medium text-white hover:bg-red-700 transition-colors cursor-pointer disabled:opacity-50"
              >
                <Unlink size={12} />
                切断
              </button>
            )}
            <button
              onClick={handleCancelConnection}
              className="rounded-md px-3 py-1.5 text-xs text-white/40 hover:text-white/70 transition-colors cursor-pointer"
            >
              キャンセル
            </button>
          </div>
        </div>
      )}

      {/* Gap detection results panel */}
      {isGapPanelOpen && (
        <GapSuggestionsPanel
          gaps={gapResults}
          allNodes={panelNodes}
          isApproving={createMemo.isPending}
          onClose={handleGapPanelClose}
          onApprove={handleGapApprove}
          onDismiss={handleGapDismiss}
        />
      )}
      </div>
    </div>
  );
};
