import { useState, useCallback, useMemo } from "react";
import { Loader2, FileText, Plus } from "lucide-react";
import {
  useGraphData,
  useGraph3DData,
  useCustomAxesGraph,
} from "@/features/graph";
import { useTagList } from "@/features/tag";
import {
  GraphViewer,
  Graph3DViewer,
  NodeDetailPanel,
  ViewToggle,
  AxisSelector,
  CreateMemoDialog,
} from "@/widgets/graph";
import type { GraphNode, Graph3DNode } from "@/entities/graph";

type ViewMode = "2d" | "3d";

type CustomAxesState = {
  x: string | null;
  y: string | null;
  z: string | null;
};

export const GraphPage = () => {
  const [viewMode, setViewMode] = useState<ViewMode>("2d");
  const { data: graphData, isLoading: isLoading2D } = useGraphData();
  const { data: graph3DData, isLoading: isLoading3D } = useGraph3DData();
  const [selectedNodeId, setSelectedNodeId] = useState<string | null>(null);
  const [isCreateDialogOpen, setIsCreateDialogOpen] = useState(false);
  const [customAxes, setCustomAxes] = useState<CustomAxesState>({
    x: null,
    y: null,
    z: null,
  });

  const { data: tags } = useTagList();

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
    useCustomAxesGraph(customAxesParams);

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

  const handleNodeSelect = useCallback((nodeId: string) => {
    setSelectedNodeId((prev) => (prev === nodeId ? null : nodeId));
  }, []);

  const handlePaneClick = useCallback(() => {
    setSelectedNodeId(null);
  }, []);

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
      <div className="flex h-full items-center justify-center">
        <Loader2 size={24} className="text-white/30 animate-spin" />
      </div>
    );
  }

  if (!hasData) {
    return (
      <div className="flex h-full flex-col items-center justify-center text-white/20">
        <FileText size={48} strokeWidth={1} />
        <p className="mt-4 text-sm">
          メモを追加してナレッジグラフを構築しましょう
        </p>
      </div>
    );
  }

  return (
    <div className="relative h-full w-full">
      <ViewToggle mode={viewMode} onModeChange={setViewMode} />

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
        />
      )}

      {viewMode === "3d" && active3DData && (
        <Graph3DViewer
          graphData={active3DData}
          selectedNodeId={selectedNodeId}
          onNodeSelect={handleNodeSelect}
          onPaneClick={handlePaneClick}
          axisLabels={axisLabels}
        />
      )}

      {selectedNode && (
        <NodeDetailPanel
          node={selectedNode}
          edges={panelEdges}
          allNodes={panelNodes}
          onClose={() => setSelectedNodeId(null)}
          onNodeFocus={handleNodeSelect}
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
    </div>
  );
};
