export type Tag = {
  id: string;
  name: string;
  parent_id: string | null;
  created_at: string;
};

export type TagTreeNode = {
  tag: Tag;
  children: TagTreeNode[];
};
