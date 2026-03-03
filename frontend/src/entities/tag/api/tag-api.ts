import { apiClient } from "@/shared/api";
import type { Tag, TagTreeNode } from "@/entities/tag/model";

export const tagApi = {
  getAll: async (): Promise<Tag[]> => {
    const { data } = await apiClient.get<Tag[]>("/tags");
    return data;
  },

  getTree: async (): Promise<TagTreeNode[]> => {
    const { data } = await apiClient.get<TagTreeNode[]>("/tags/tree");
    return data;
  },

  create: async (name: string, parent_id?: string): Promise<Tag> => {
    const { data } = await apiClient.post<Tag>("/tags", { name, parent_id });
    return data;
  },

  delete: async (id: string): Promise<void> => {
    await apiClient.delete(`/tags/${id}`);
  },
};
