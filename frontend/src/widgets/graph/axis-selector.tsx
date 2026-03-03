import { useCallback } from "react";
import { RotateCcw } from "lucide-react";

type AxisSelectorProps = {
  tags: string[];
  xAxis: string | null;
  yAxis: string | null;
  zAxis: string | null;
  onAxesChange: (x: string | null, y: string | null, z: string | null) => void;
};

const AXIS_LABELS = [
  { key: "X", label: "X軸 (横)" },
  { key: "Y", label: "Y軸 (縦)" },
  { key: "Z", label: "Z軸 (奥行)" },
] as const;
const AXIS_COLORS = {
  X: "border-red-400/40 focus:border-red-400/70",
  Y: "border-green-400/40 focus:border-green-400/70",
  Z: "border-blue-400/40 focus:border-blue-400/70",
} as const;

export const AxisSelector = ({
  tags,
  xAxis,
  yAxis,
  zAxis,
  onAxesChange,
}: AxisSelectorProps) => {
  const axes = [xAxis, yAxis, zAxis] as const;

  const handleChange = useCallback(
    (index: number, value: string) => {
      const next = [...axes] as [string | null, string | null, string | null];
      next[index] = value === "" ? null : value;
      onAxesChange(next[0], next[1], next[2]);
    },
    [axes, onAxesChange],
  );

  const handleReset = useCallback(() => {
    onAxesChange(null, null, null);
  }, [onAxesChange]);

  const hasAnyAxis = xAxis !== null || yAxis !== null || zAxis !== null;

  return (
    <div className="absolute top-4 right-4 z-10 flex items-center gap-2 rounded-lg bg-[#1e293b]/90 backdrop-blur-sm border border-white/10 px-3 py-2">
      {AXIS_LABELS.map((axis, i) => (
        <div key={axis.key} className="flex items-center gap-1.5">
          <span className="text-[10px] font-semibold text-white/50">
            {axis.label}
          </span>
          <select
            value={axes[i] ?? ""}
            onChange={(e) => handleChange(i, e.target.value)}
            className={`h-7 rounded border bg-[#0f172a]/80 px-2 text-xs text-white/80 outline-none transition-colors cursor-pointer ${AXIS_COLORS[axis.key]}`}
          >
            <option value="">---</option>
            {tags.map((tag) => (
              <option key={tag} value={tag}>
                {tag}
              </option>
            ))}
          </select>
        </div>
      ))}

      {hasAnyAxis && (
        <button
          onClick={handleReset}
          className="ml-1 flex items-center gap-1 rounded px-2 py-1 text-[10px] font-medium text-white/40 transition-colors hover:bg-white/5 hover:text-white/70 cursor-pointer"
          title="PCAモードに戻す"
        >
          <RotateCcw size={10} />
          <span>リセット</span>
        </button>
      )}
    </div>
  );
};
