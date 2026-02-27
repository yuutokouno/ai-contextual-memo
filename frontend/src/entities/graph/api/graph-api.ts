import { apiClient } from "@/shared/api";
import type {
  GraphData,
  Graph3DData,
  GapDetectionResponse,
} from "@/entities/graph/model";

export const graphApi = {
  getGraph: async (): Promise<GraphData> => {
    const { data } = await apiClient.get<GraphData>("/memos/graph");
    return data;
  },
  getGraph3D: async (): Promise<Graph3DData> => {
    const { data } = await apiClient.get<Graph3DData>("/memos/graph/3d");
    return data;
  },

  getGraph3DCustomAxes: async (
    xAxis: string,
    yAxis: string,
    zAxis: string,
  ): Promise<Graph3DData> => {
    const { data } = await apiClient.post<Graph3DData>(
      "/memos/graph/3d/custom-axes",
      {
        x_axis: xAxis,
        y_axis: yAxis,
        z_axis: zAxis,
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
    maxPairs: number = 5,
  ): Promise<GapDetectionResponse> => {
    const { data } = await apiClient.post<GapDetectionResponse>(
      "/memos/graph/gaps",
      { max_pairs: maxPairs },
    );
    return data;
  },
};
