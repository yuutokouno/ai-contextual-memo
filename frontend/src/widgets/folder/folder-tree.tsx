import { useState } from "react";
import {
  Folder,
  FolderOpen,
  ChevronRight,
  ChevronDown,
  Plus,
  Inbox,
  Loader2,
} from "lucide-react";
import { useFolderTree } from "@/features/folder/folder-tree";
import { useCreateFolder } from "@/features/folder/create-folder";
import type { FolderTreeNode } from "@/entities/folder";

type FolderTreeItemProps = {
  node: FolderTreeNode;
  selectedFolderId: string | null;
  onSelect: (folderId: string | null) => void;
  depth: number;
};

const FolderTreeItem = ({
  node,
  selectedFolderId,
  onSelect,
  depth,
}: FolderTreeItemProps) => {
  const [isExpanded, setIsExpanded] = useState(false);
  const hasChildren = node.children.length > 0;
  const isSelected = selectedFolderId === node.folder.id;

  return (
    <div>
      <button
        onClick={() => onSelect(node.folder.id)}
        className={`flex w-full items-center gap-1.5 rounded-lg px-2 py-1.5 text-sm transition-colors cursor-pointer ${
          isSelected
            ? "bg-indigo-600/20 text-indigo-300"
            : "text-white/60 hover:bg-white/5 hover:text-white/80"
        }`}
        style={{ paddingLeft: `${depth * 12 + 8}px` }}
      >
        {hasChildren ? (
          <button
            onClick={(e) => {
              e.stopPropagation();
              setIsExpanded(!isExpanded);
            }}
            className="shrink-0 p-0.5 rounded hover:bg-white/10 transition-colors cursor-pointer"
          >
            {isExpanded ? (
              <ChevronDown size={12} />
            ) : (
              <ChevronRight size={12} />
            )}
          </button>
        ) : (
          <span className="w-[16px] shrink-0" />
        )}
        {isSelected || isExpanded ? (
          <FolderOpen size={14} className="shrink-0 text-indigo-400" />
        ) : (
          <Folder size={14} className="shrink-0" />
        )}
        <span className="truncate">{node.folder.name}</span>
      </button>
      {isExpanded &&
        hasChildren &&
        node.children.map((child) => (
          <FolderTreeItem
            key={child.folder.id}
            node={child}
            selectedFolderId={selectedFolderId}
            onSelect={onSelect}
            depth={depth + 1}
          />
        ))}
    </div>
  );
};

type FolderTreeSidebarProps = {
  selectedFolderId: string | null;
  onSelectFolder: (folderId: string | null) => void;
};

export const FolderTreeSidebar = ({
  selectedFolderId,
  onSelectFolder,
}: FolderTreeSidebarProps) => {
  const { data: folderTree = [], isLoading } = useFolderTree();
  const createFolder = useCreateFolder();
  const [isAdding, setIsAdding] = useState(false);
  const [newFolderName, setNewFolderName] = useState("");

  const handleCreateFolder = () => {
    const name = newFolderName.trim();
    if (!name) return;
    createFolder.mutate(
      { name },
      {
        onSuccess: () => {
          setNewFolderName("");
          setIsAdding(false);
        },
      },
    );
  };

  // "all" means no folder filter; "uncategorized" means folder_id is null
  const isAllSelected = selectedFolderId === null;
  const isUncategorizedSelected = selectedFolderId === "__uncategorized__";

  return (
    <aside className="w-60 shrink-0 border-r border-white/5 bg-white/[0.02] flex flex-col h-full overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-3 py-3 border-b border-white/5">
        <span className="text-xs font-semibold tracking-wider text-white/40 uppercase">
          Folders
        </span>
        <button
          onClick={() => setIsAdding(true)}
          className="rounded p-1 text-white/30 hover:text-white/60 hover:bg-white/5 transition-colors cursor-pointer"
          title="フォルダを追加"
        >
          <Plus size={14} />
        </button>
      </div>

      {/* Folder list */}
      <div className="flex-1 overflow-y-auto px-2 py-2 space-y-0.5">
        {/* All memos */}
        <button
          onClick={() => onSelectFolder(null)}
          className={`flex w-full items-center gap-1.5 rounded-lg px-2 py-1.5 text-sm transition-colors cursor-pointer ${
            isAllSelected
              ? "bg-indigo-600/20 text-indigo-300"
              : "text-white/60 hover:bg-white/5 hover:text-white/80"
          }`}
        >
          <span className="w-[16px] shrink-0" />
          <Folder size={14} className="shrink-0" />
          <span className="truncate">すべて</span>
        </button>

        {/* Uncategorized */}
        <button
          onClick={() => onSelectFolder("__uncategorized__")}
          className={`flex w-full items-center gap-1.5 rounded-lg px-2 py-1.5 text-sm transition-colors cursor-pointer ${
            isUncategorizedSelected
              ? "bg-indigo-600/20 text-indigo-300"
              : "text-white/60 hover:bg-white/5 hover:text-white/80"
          }`}
        >
          <span className="w-[16px] shrink-0" />
          <Inbox size={14} className="shrink-0" />
          <span className="truncate">未分類</span>
        </button>

        {/* Separator */}
        {folderTree.length > 0 && (
          <div className="border-t border-white/5 my-1.5" />
        )}

        {/* Loading */}
        {isLoading && (
          <div className="flex items-center justify-center py-4">
            <Loader2 size={16} className="text-white/30 animate-spin" />
          </div>
        )}

        {/* Tree items */}
        {folderTree.map((node) => (
          <FolderTreeItem
            key={node.folder.id}
            node={node}
            selectedFolderId={selectedFolderId}
            onSelect={onSelectFolder}
            depth={0}
          />
        ))}

        {/* Inline create */}
        {isAdding && (
          <div className="px-2 py-1">
            <input
              autoFocus
              value={newFolderName}
              onChange={(e) => setNewFolderName(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") handleCreateFolder();
                if (e.key === "Escape") {
                  setIsAdding(false);
                  setNewFolderName("");
                }
              }}
              onBlur={() => {
                if (!newFolderName.trim()) {
                  setIsAdding(false);
                  setNewFolderName("");
                }
              }}
              placeholder="フォルダ名..."
              className="w-full rounded-md bg-white/5 border border-white/10 px-2 py-1 text-sm text-white placeholder:text-white/30 focus:outline-none focus:border-indigo-500/50"
            />
            {createFolder.isPending && (
              <div className="flex items-center justify-center py-1">
                <Loader2 size={12} className="text-white/30 animate-spin" />
              </div>
            )}
          </div>
        )}
      </div>
    </aside>
  );
};
