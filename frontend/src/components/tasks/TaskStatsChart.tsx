import { useState } from "react";
import type { TaskStatusTotals } from "../../api/types";
import { Skeleton } from "../ui/Skeleton";
import { cn } from "../ui/cn";

const SEGMENTS: Array<{
  key: keyof TaskStatusTotals;
  label: string;
  color: string;
}> = [
  { key: "in_queue", label: "In queue", color: "#eab308" },
  { key: "started", label: "Started", color: "#3b82f6" },
  { key: "succeeded", label: "Succeeded", color: "#22c55e" },
  { key: "failed", label: "Failed", color: "#ef4444" },
];

const trackClass =
  "h-3 w-full overflow-hidden rounded-full bg-slate-300/40 ring-1 ring-inset ring-slate-900/10 dark:bg-gray-600/35 dark:ring-white/15";

export function TaskStatsChart({
  totals,
  isLoading,
}: {
  totals?: TaskStatusTotals;
  isLoading: boolean;
}) {
  const [hoverKey, setHoverKey] = useState<keyof TaskStatusTotals | null>(null);

  if (isLoading) {
    return <Skeleton className="mb-4 h-3 w-full rounded-full" />;
  }

  if (!totals) {
    return null;
  }

  const sum =
    totals.in_queue + totals.started + totals.succeeded + totals.failed;

  if (sum === 0) {
    return (
      <p className="mb-4 text-xs text-gray-500 dark:text-gray-400">
        No tasks in the current scan window.
      </p>
    );
  }

  const hoverSeg = SEGMENTS.find((s) => s.key === hoverKey);

  return (
    <div className="relative mb-4 pt-1">
      <div
        className={trackClass}
        role="img"
        aria-label="Task status distribution"
      >
        <div className="flex h-full w-full">
          {SEGMENTS.map((seg) => {
            const count = totals[seg.key];
            if (count <= 0) return null;
            const pct = (count / sum) * 100;
            return (
              <span
                key={seg.key}
                title={`${seg.label}: ${count}`}
                style={{
                  width: `${pct}%`,
                  backgroundColor: seg.color,
                  opacity: hoverKey === seg.key || hoverKey === null ? 1 : 0.55,
                }}
                className="h-full min-w-0 transition-opacity"
                onMouseEnter={() => setHoverKey(seg.key)}
                onMouseLeave={() => setHoverKey(null)}
              />
            );
          })}
        </div>
      </div>
      {hoverSeg && (
        <div
          className={cn(
            "pointer-events-none absolute left-1/2 top-0 z-10 -translate-x-1/2 -translate-y-full pb-1",
            "rounded-md border px-2 py-1 text-xs shadow-sm",
            "border-slate-300/80 bg-surface text-gray-900",
            "dark:border-gray-600 dark:bg-gray-800 dark:text-gray-100",
          )}
        >
          <span style={{ color: hoverSeg.color }}>{hoverSeg.label}</span>
          {": "}
          <span className="tabular-nums font-medium text-gray-800 dark:text-gray-200">
            {totals[hoverSeg.key]}
          </span>
        </div>
      )}
    </div>
  );
}
