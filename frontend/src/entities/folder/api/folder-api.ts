import { apiClient } from "@/shared/api";
import type { Folder, FolderTreeNode } from "@/entities/folder/model";

export const folderApi = {
  getAll: async (): Promise<Folder[]> => {
    const { data } = await apiClient.get<Folder[]>("/folders");
    return data;
  },

  getTree: async (): Promise<FolderTreeNode[]> => {
    const { data } = await apiClient.get<FolderTreeNode[]>("/folders/tree");
    return data;
  },

  create: async (name: string, parent_id?: string): Promise<Folder> => {
    const { data } = await apiClient.post<Folder>("/folders", {
      name,
      parent_id,
    });
    return data;
  },

  update: async (id: string, name: string): Promise<Folder> => {
    const { data } = await apiClient.patch<Folder>(`/folders/${id}`, { name });
    return data;
  },

  delete: async (id: string): Promise<void> => {
    await apiClient.delete(`/folders/${id}`);
  },
};
