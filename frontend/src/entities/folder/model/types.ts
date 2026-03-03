export type Folder = {
  id: string;
  name: string;
  parent_id: string | null;
  created_at: string;
};

export type FolderTreeNode = {
  folder: Folder;
  children: FolderTreeNode[];
};
