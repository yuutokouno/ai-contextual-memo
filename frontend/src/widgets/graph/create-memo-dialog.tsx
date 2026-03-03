import { useState, useRef, useEffect } from "react";
import { Loader2 } from "lucide-react";
import { useCreateMemo } from "@/features/memo/create-memo";

type CreateMemoDialogProps = {
  isOpen: boolean;
  onClose: () => void;
};

export const CreateMemoDialog = ({ isOpen, onClose }: CreateMemoDialogProps) => {
  const [content, setContent] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const createMemo = useCreateMemo();

  // Focus textarea when dialog opens
  useEffect(() => {
    if (isOpen && textareaRef.current) {
      textareaRef.current.focus();
    }
  }, [isOpen]);

  const handleCreate = () => {
    if (!content.trim()) return;
    createMemo.mutate(content, {
      onSuccess: () => {
        setContent("");
        onClose();
      },
    });
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    // Submit with Cmd/Ctrl + Enter
    if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) {
      e.preventDefault();
      handleCreate();
    }
  };

  const handleBackdropClick = (e: React.MouseEvent) => {
    if (e.target === e.currentTarget) {
      onClose();
    }
  };

  if (!isOpen) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm"
      onClick={handleBackdropClick}
    >
      <div className="bg-[#1e293b] border border-white/10 rounded-xl p-6 max-w-lg w-full shadow-2xl mx-4">
        <h2 className="text-lg font-semibold text-white mb-4">
          新しいメモを作成
        </h2>

        <textarea
          ref={textareaRef}
          value={content}
          onChange={(e) => setContent(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="メモの内容を入力..."
          className="w-full h-40 bg-white/5 border border-white/10 text-white/80 rounded-lg p-3 resize-none placeholder:text-white/30 focus:outline-none focus:border-indigo-500/50 text-sm leading-relaxed"
        />

        <div className="mt-4 flex items-center justify-end gap-2">
          <button
            onClick={onClose}
            className="text-white/40 hover:text-white/70 px-4 py-2 text-sm transition-colors cursor-pointer"
          >
            キャンセル
          </button>
          <button
            onClick={handleCreate}
            disabled={createMemo.isPending || !content.trim()}
            className="flex items-center gap-1.5 bg-indigo-600 text-white hover:bg-indigo-700 px-4 py-2 rounded-lg text-sm font-medium transition-colors disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer"
          >
            {createMemo.isPending && (
              <Loader2 size={14} className="animate-spin" />
            )}
            作成
          </button>
        </div>
      </div>
    </div>
  );
};
