import { apiClient } from "@/shared/api";
import type {
  GraphData,
  Graph3DData,
  GapDetectionResponse,
} from "@/entities/graph/model";

export const graphApi = {
  getGraph: async (folderId?: string | null): Promise<GraphData> => {
    const params = folderId ? { folder_id: folderId } : {};
    const { data } = await apiClient.get<GraphData>("/memos/graph", { params });
    return data;
  },
  getGraph3D: async (folderId?: string | null): Promise<Graph3DData> => {
    const params = folderId ? { folder_id: folderId } : {};
    const { data } = await apiClient.get<Graph3DData>("/memos/graph/3d", {
      params,
    });
    return data;
  },

  getGraph3DCustomAxes: async (
    xAxis: string,
    yAxis: string,
    zAxis: string,
    folderId?: string | null,
  ): Promise<Graph3DData> => {
    const { data } = await apiClient.post<Graph3DData>(
      "/memos/graph/3d/custom-axes",
      {
        x_axis: xAxis,
        y_axis: yAxis,
        z_axis: zAxis,
        folder_id: folderId ?? null,
      },
    );
    return data;
  },

  addManualEdge: async (
    sourceId: string,
    targetId: string,
  ): Promise<void> => {
    await apiClient.post("/memos/edges/manual", {
      source_id: sourceId,
      target_id: targetId,
    });
  },

  removeManualEdge: async (
    sourceId: string,
    targetId: string,
  ): Promise<void> => {
    await apiClient.delete("/memos/edges/manual", {
      data: { source_id: sourceId, target_id: targetId },
    });
  },

  detectGaps: async (
    sourceId: string,
    targetId: string,
  ): Promise<GapDetectionResponse> => {
    const { data } = await apiClient.post<GapDetectionResponse>(
      "/memos/graph/gaps",
      { source_id: sourceId, target_id: targetId },
    );
    return data;
  },
};
