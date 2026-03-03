import { Tag } from "lucide-react";
import type { GraphNode } from "@/entities/graph";

type NodeHoverPreviewProps = {
  node: GraphNode;
  position: { x: number; y: number };
};

export const NodeHoverPreview = ({ node, position }: NodeHoverPreviewProps) => {
  const preview =
    node.content.length > 100
      ? node.content.slice(0, 100) + "..."
      : node.content;

  return (
    <div
      className="fixed z-50 max-w-xs rounded-lg border border-white/10 bg-[#0f172a]/95 px-3 py-2 shadow-xl backdrop-blur-sm pointer-events-none"
      style={{
        left: position.x + 12,
        top: position.y + 12,
      }}
    >
      <p className="text-xs text-white/80 leading-relaxed whitespace-pre-wrap break-words">
        {preview}
      </p>
      {node.tags.length > 0 && (
        <div className="mt-1.5 flex flex-wrap gap-1">
          {node.tags.slice(0, 3).map((tag) => (
            <span
              key={tag}
              className="inline-flex items-center gap-0.5 rounded-full bg-indigo-500/15 px-2 py-0.5 text-[10px] text-indigo-300"
            >
              <Tag size={8} />
              {tag}
            </span>
          ))}
        </div>
      )}
    </div>
  );
};
