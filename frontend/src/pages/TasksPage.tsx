import { useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  ChevronLeft,
  ChevronRight,
  Info,
  RefreshCw,
  RotateCw,
  XCircle,
} from "lucide-react";
import { tasksApi, type TaskListParams } from "../api/tasks";
import type {
  Task,
  TaskDetail,
  TaskRetentionInfo,
  TaskStatus,
} from "../api/types";
import { formatUserDateTime } from "../lib/datetime";
import { Button } from "../components/ui/Button";
import { Modal } from "../components/ui/Modal";
import { Skeleton } from "../components/ui/Skeleton";
import { Badge } from "../components/ui/Badge";
import { QueryAccessGate } from "../components/QueryAccessGate";
import { TaskStatsChart } from "../components/tasks/TaskStatsChart";
import { TaskParametersView } from "../components/tasks/TaskParametersView";
import { cn } from "../components/ui/cn";
import { pushApiError } from "../store/notifications";
import { showToast } from "../components/ui/Toast";
import { ApiError } from "../api/client";
import { Tooltip } from "../components/ui/Tooltip";

function formatRetentionDuration(seconds: number): string {
  if (seconds >= 86400 && seconds % 86400 === 0) {
    const days = seconds / 86400;
    return `${days} day${days === 1 ? "" : "s"}`;
  }
  if (seconds >= 3600 && seconds % 3600 === 0) {
    const hours = seconds / 3600;
    return `${hours} hour${hours === 1 ? "" : "s"}`;
  }
  if (seconds >= 60 && seconds % 60 === 0) {
    const minutes = seconds / 60;
    return `${minutes} minute${minutes === 1 ? "" : "s"}`;
  }
  return `${seconds} seconds`;
}

function TaskRetentionTooltip({
  retention,
}: {
  retention: TaskRetentionInfo | undefined;
}) {
  const defaultResult = retention?.default_result_ttl_seconds ?? 3600;
  const defaultFailure = retention?.default_failure_ttl_seconds ?? 86400;
  const transformator = retention?.transformator_result_ttl_seconds ?? 7200;
  const scanLimit = retention?.scan_limit_per_registry ?? 500;
  const housekeeping =
    retention?.housekeeping_schedule ?? "Every 6 hours (UTC)";

  return (
    <Tooltip
      side="bottom"
      align="start"
      content={
        <span className="block max-w-xs text-left text-xs leading-relaxed">
          <strong className="font-semibold">Job retention</strong>
          <br />
          Finished tasks are removed from the broker after their result TTL.
          Most tasks use the server default (
          {formatRetentionDuration(defaultResult)}). Transformator runs are kept
          for {formatRetentionDuration(transformator)}.
          <br />
          <br />
          Failed and canceled tasks are kept for{" "}
          {formatRetentionDuration(defaultFailure)}. Expired registry entries
          are trimmed {housekeeping.toLowerCase()}.
          <br />
          <br />
          This page lists and filters within the newest {scanLimit} jobs per
          queue and state.
        </span>
      }
    >
      <button
        type="button"
        className="rounded p-0.5 text-gray-400 hover:bg-slate-100 hover:text-gray-600 dark:hover:bg-gray-800 dark:hover:text-gray-300"
        aria-label="How long tasks are kept"
      >
        <Info className="h-4 w-4" aria-hidden />
      </button>
    </Tooltip>
  );
}

const STATUS_OPTIONS: Array<{ value: "" | TaskStatus; label: string }> = [
  { value: "", label: "All" },
  { value: "queued", label: "Queued" },
  { value: "started", label: "Running" },
  { value: "scheduled", label: "Scheduled" },
  { value: "deferred", label: "Deferred" },
  { value: "finished", label: "Finished" },
  { value: "failed", label: "Failed" },
  { value: "canceled", label: "Canceled" },
];

type EnqueuedWindow = "" | "1h" | "24h" | "7d" | "30d" | "custom";

const ENQUEUED_WINDOW_OPTIONS: Array<{ value: EnqueuedWindow; label: string }> =
  [
    { value: "", label: "Any time" },
    { value: "1h", label: "Last hour" },
    { value: "24h", label: "Last 24 hours" },
    { value: "7d", label: "Last 7 days" },
    { value: "30d", label: "Last 30 days" },
    { value: "custom", label: "Custom range…" },
  ];

const PAGE_SIZE = 50;

const filterInputClass =
  "mt-1 w-full min-w-0 rounded border border-slate-300 bg-surface px-2 py-1 text-xs font-normal normal-case dark:border-gray-600 dark:bg-gray-800";

function formatTaskDateTime(value: string | null | undefined): string {
  return formatUserDateTime(value, "seconds");
}

function localDateTimeToIso(local: string): string | undefined {
  if (!local.trim()) return undefined;
  const date = new Date(local);
  return Number.isNaN(date.getTime()) ? undefined : date.toISOString();
}

function enqueuedPresetRange(window: EnqueuedWindow): {
  from?: string;
  to?: string;
} {
  if (!window || window === "custom") return {};
  const now = Date.now();
  const ms =
    window === "1h"
      ? 60 * 60 * 1000
      : window === "24h"
        ? 24 * 60 * 60 * 1000
        : window === "7d"
          ? 7 * 24 * 60 * 60 * 1000
          : 30 * 24 * 60 * 60 * 1000;
  return { from: new Date(now - ms).toISOString() };
}

function statusVariant(
  status: TaskStatus,
): "default" | "success" | "warning" | "error" {
  switch (status) {
    case "finished":
      return "success";
    case "failed":
      return "error";
    case "started":
      return "warning";
    default:
      return "default";
  }
}

function canCancel(task: { status: TaskStatus; task_type: string }): boolean {
  if (task.status === "started" && task.task_type === "Transformator") {
    return false;
  }
  return (
    task.status === "queued" ||
    task.status === "started" ||
    task.status === "scheduled" ||
    task.status === "deferred"
  );
}

function formatJson(value: unknown): string {
  if (value === undefined || value === null) return "—";
  try {
    return JSON.stringify(value, null, 2);
  } catch {
    return String(value);
  }
}

function formatTaskResult(value: unknown): string {
  if (typeof value === "string") return value;
  return formatJson(value);
}

function TaskDetailModal({
  taskId,
  summary,
  onClose,
  onCanceled,
  onRetried,
}: {
  taskId: string;
  summary: Task;
  onClose: () => void;
  onCanceled: () => void;
  onRetried: () => void;
}) {
  const qc = useQueryClient();
  const { data: detail, isLoading } = useQuery({
    queryKey: ["tasks", taskId],
    queryFn: ({ signal }) => tasksApi.get(taskId, signal),
  });

  const task: TaskDetail = detail ?? summary;

  const cancelMut = useMutation({
    mutationFn: () => tasksApi.cancel(task.id),
    onSuccess: () => {
      showToast(`Canceled task ${task.id}`);
      onCanceled();
      onClose();
    },
    onError: (e: Error) => pushApiError("Failed to cancel task", e),
  });

  const retryMut = useMutation({
    mutationFn: () => tasksApi.retry(task.id),
    onSuccess: (updated) => {
      showToast(`Task ${task.id} re-queued`);
      void qc.setQueryData(["tasks", taskId], updated);
      onRetried();
    },
    onError: (e: Error) => pushApiError("Failed to retry task", e),
  });

  return (
    <Modal
      open
      onClose={onClose}
      title="Background task"
      size="2xl"
      footer={
        <>
          {task.status === "failed" && task.stacktrace && (
            <Button
              variant="secondary"
              size="sm"
              loading={retryMut.isPending}
              onClick={() => retryMut.mutate()}
            >
              <RotateCw className="h-4 w-4" />
              Retry
            </Button>
          )}
          {canCancel(task) && (
            <Button
              variant="danger"
              size="sm"
              loading={cancelMut.isPending}
              onClick={() => cancelMut.mutate()}
            >
              <XCircle className="h-4 w-4" />
              Cancel task
            </Button>
          )}
          <Button variant="ghost" onClick={onClose}>
            Close
          </Button>
        </>
      }
    >
      {isLoading && !detail && (
        <Skeleton className="mb-4 h-24 w-full rounded-md" />
      )}
      <dl className="space-y-3 text-sm">
        <div className="flex flex-wrap gap-4">
          <div>
            <dt className="text-xs font-medium uppercase text-gray-500">
              Status
            </dt>
            <dd className="mt-1">
              <Badge variant={statusVariant(task.status)}>{task.status}</Badge>
            </dd>
          </div>
          <div>
            <dt className="text-xs font-medium uppercase text-gray-500">
              Task type
            </dt>
            <dd className="mt-0.5">{task.task_type}</dd>
          </div>
          {task.display_name && (
            <div>
              <dt className="text-xs font-medium uppercase text-gray-500">
                Name
              </dt>
              <dd className="mt-0.5">{task.display_name}</dd>
            </div>
          )}
          <div>
            <dt className="text-xs font-medium uppercase text-gray-500">
              Namespace
            </dt>
            <dd className="mt-0.5">{task.namespace || "—"}</dd>
          </div>
          {task.config_path && (
            <div>
              <dt className="text-xs font-medium uppercase text-gray-500">
                Config
              </dt>
              <dd className="mt-0.5 font-mono text-xs">{task.config_path}</dd>
            </div>
          )}
          {task.transformators && task.transformators.length > 0 && (
            <div>
              <dt className="text-xs font-medium uppercase text-gray-500">
                Transformators
              </dt>
              <dd className="mt-0.5">{task.transformators.join(", ")}</dd>
            </div>
          )}
        </div>
        <div>
          <dt className="text-xs font-medium uppercase text-gray-500">ID</dt>
          <dd className="mt-0.5 font-mono text-xs break-all">{task.id}</dd>
        </div>
        <div className="grid gap-3 sm:grid-cols-3">
          <div>
            <dt className="text-xs font-medium uppercase text-gray-500">
              Enqueued
            </dt>
            <dd className="mt-0.5 font-mono text-xs">
              {formatTaskDateTime(task.enqueued_at)}
            </dd>
          </div>
          <div>
            <dt className="text-xs font-medium uppercase text-gray-500">
              Started
            </dt>
            <dd className="mt-0.5 font-mono text-xs">
              {formatTaskDateTime(task.started_at)}
            </dd>
          </div>
          <div>
            <dt className="text-xs font-medium uppercase text-gray-500">
              Ended
            </dt>
            <dd className="mt-0.5 font-mono text-xs">
              {formatTaskDateTime(task.ended_at)}
            </dd>
          </div>
        </div>
        {"parameters" in task && task.parameters != null && (
          <div>
            <dt className="mb-2 text-xs font-medium uppercase text-gray-500">
              Parameters
            </dt>
            <dd>
              <TaskParametersView parameters={task.parameters} />
            </dd>
          </div>
        )}
        {"result" in task && task.result != null && (
          <div>
            <dt className="text-xs font-medium uppercase text-gray-500">
              Output
            </dt>
            <dd className="mt-0.5 max-h-48 overflow-auto rounded-md bg-slate-50 p-2 font-mono text-xs dark:bg-gray-800">
              <pre className="whitespace-pre-wrap">
                {formatTaskResult(task.result)}
              </pre>
            </dd>
          </div>
        )}
        {task.error_summary && (
          <div>
            <dt className="text-xs font-medium uppercase text-gray-500">
              {task.stacktrace ? "Stack trace" : "Error"}
            </dt>
            <dd className="mt-0.5 max-h-64 overflow-auto whitespace-pre-wrap rounded-md bg-red-50 p-2 font-mono text-xs text-red-900 dark:bg-red-950/40 dark:text-red-200">
              {task.stacktrace || task.error_summary}
            </dd>
          </div>
        )}
      </dl>
    </Modal>
  );
}

export function TasksPage({ scopedNamespace }: { scopedNamespace?: string }) {
  const showNamespaceColumn = !scopedNamespace;
  const qc = useQueryClient();
  const [page, setPage] = useState(1);
  const [filters, setFilters] = useState({
    status: "" as "" | TaskStatus,
    task_type: "",
    namespace: "",
    name: "",
    id: "",
    enqueued_window: "" as EnqueuedWindow,
    enqueued_from_local: "",
    enqueued_to_local: "",
  });
  const [selected, setSelected] = useState<Task | null>(null);

  const statsQueryKey = useMemo(
    () => ["tasks", "stats", scopedNamespace ?? "all"] as const,
    [scopedNamespace],
  );

  const { data: statsData, isLoading: statsLoading } = useQuery({
    queryKey: statsQueryKey,
    queryFn: ({ signal }) => tasksApi.stats(scopedNamespace, signal),
    refetchInterval: 30_000,
  });

  const listParams: TaskListParams = useMemo(() => {
    const p: TaskListParams = { page, page_size: PAGE_SIZE };
    if (scopedNamespace) p.namespace = scopedNamespace;
    if (filters.status) p.status = filters.status;
    if (filters.task_type) p.task_type = filters.task_type;
    if (!scopedNamespace && filters.namespace) p.namespace = filters.namespace;
    if (filters.name.trim()) p.name = filters.name.trim();
    if (filters.id.trim()) p.id = filters.id.trim();
    if (filters.enqueued_window === "custom") {
      const from = localDateTimeToIso(filters.enqueued_from_local);
      const to = localDateTimeToIso(filters.enqueued_to_local);
      if (from) p.enqueued_from = from;
      if (to) p.enqueued_to = to;
    } else {
      const range = enqueuedPresetRange(filters.enqueued_window);
      if (range.from) p.enqueued_from = range.from;
      if (range.to) p.enqueued_to = range.to;
    }
    return p;
  }, [filters, page, scopedNamespace]);

  const queryKey = useMemo(() => ["tasks", "list", listParams], [listParams]);

  const { data, isLoading, isError, error, isFetching, refetch } = useQuery({
    queryKey,
    queryFn: ({ signal }) => tasksApi.list(listParams, signal),
    refetchInterval: 10_000,
  });

  const inspectionUnavailable =
    isError && error instanceof ApiError && error.status === 503;

  const totalPages = data ? Math.max(1, Math.ceil(data.total / PAGE_SIZE)) : 1;

  const setFilter = <K extends keyof typeof filters>(
    key: K,
    value: (typeof filters)[K],
  ) => {
    setPage(1);
    setFilters((f) => ({ ...f, [key]: value }));
  };

  const taskTypeOptions = statsData?.task_types ?? [];
  const namespaceOptions = statsData?.namespaces ?? [];

  return (
    <div className="flex h-full min-h-0 w-full flex-col">
      <div className="min-h-0 flex-1 overflow-y-auto">
        <div className="mx-auto max-w-6xl px-6 py-8">
          <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
            <h1 className="flex items-center gap-2 text-xl font-bold text-gray-900 dark:text-gray-100">
              Background tasks
              <TaskRetentionTooltip retention={statsData?.retention} />
            </h1>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => {
                void refetch();
                void qc.invalidateQueries({ queryKey: statsQueryKey });
              }}
              disabled={isFetching}
            >
              <RefreshCw
                className={cn("h-4 w-4", isFetching && "animate-spin")}
              />
              Refresh
            </Button>
          </div>

          <TaskStatsChart totals={statsData?.totals} isLoading={statsLoading} />

          {inspectionUnavailable && (
            <div className="mb-4 rounded-lg border border-amber-300 bg-amber-50 px-4 py-3 text-sm text-amber-900 dark:border-amber-800 dark:bg-amber-950/30 dark:text-amber-100">
              Task inspection is not available on this API instance (Valkey
              worker stack required).
            </div>
          )}

          {isLoading && (
            <div className="space-y-2">
              {Array.from({ length: 6 }).map((_, i) => (
                <Skeleton key={i} className="h-12 w-full rounded-lg" />
              ))}
            </div>
          )}

          <QueryAccessGate
            isLoading={isLoading}
            isError={isError && !inspectionUnavailable}
            error={error}
            hasData={!!data}
            permissionDeniedMessage={
              scopedNamespace
                ? "You do not have permission to view background tasks for this namespace."
                : "Global administrator access is required to view background tasks."
            }
            loadingFallback={null}
          >
            {data && (
              <>
                <div className="overflow-hidden rounded-lg border border-slate-300 dark:border-gray-700">
                  <table className="min-w-full divide-y divide-slate-300 dark:divide-gray-700">
                    <thead className="bg-surface dark:bg-gray-800/50">
                      <tr>
                        <th className="px-3 py-2 text-left text-xs font-medium uppercase tracking-wide text-gray-500">
                          Enqueued
                        </th>
                        <th className="px-3 py-2 text-left text-xs font-medium uppercase tracking-wide text-gray-500">
                          Status
                        </th>
                        <th className="px-3 py-2 text-left text-xs font-medium uppercase tracking-wide text-gray-500">
                          Type
                        </th>
                        <th className="px-3 py-2 text-left text-xs font-medium uppercase tracking-wide text-gray-500">
                          Name
                        </th>
                        {showNamespaceColumn && (
                          <th className="px-3 py-2 text-left text-xs font-medium uppercase tracking-wide text-gray-500">
                            Namespace
                          </th>
                        )}
                        <th className="px-3 py-2 text-left text-xs font-medium uppercase tracking-wide text-gray-500">
                          ID
                        </th>
                      </tr>
                      <tr className="border-t border-slate-200 dark:border-gray-700">
                        <th className="px-3 pb-2 pt-1 align-top">
                          <select
                            aria-label="Enqueued time"
                            className={filterInputClass}
                            value={filters.enqueued_window}
                            onChange={(e) =>
                              setFilter(
                                "enqueued_window",
                                e.target.value as EnqueuedWindow,
                              )
                            }
                          >
                            {ENQUEUED_WINDOW_OPTIONS.map((opt) => (
                              <option
                                key={opt.value || "any"}
                                value={opt.value}
                              >
                                {opt.label}
                              </option>
                            ))}
                          </select>
                          {filters.enqueued_window === "custom" && (
                            <div className="mt-1 flex min-w-0 flex-nowrap items-center gap-1">
                              <input
                                type="datetime-local"
                                aria-label="Enqueued from"
                                className={cn(
                                  filterInputClass,
                                  "mt-0 min-w-0 flex-1",
                                )}
                                value={filters.enqueued_from_local}
                                onChange={(e) =>
                                  setFilter(
                                    "enqueued_from_local",
                                    e.target.value,
                                  )
                                }
                              />
                              <span
                                className="shrink-0 text-[10px] text-gray-400"
                                aria-hidden
                              >
                                –
                              </span>
                              <input
                                type="datetime-local"
                                aria-label="Enqueued to"
                                className={cn(
                                  filterInputClass,
                                  "mt-0 min-w-0 flex-1",
                                )}
                                value={filters.enqueued_to_local}
                                onChange={(e) =>
                                  setFilter("enqueued_to_local", e.target.value)
                                }
                              />
                            </div>
                          )}
                        </th>
                        <th className="px-3 pb-2 pt-1">
                          <select
                            aria-label="Filter status"
                            className={filterInputClass}
                            value={filters.status}
                            onChange={(e) =>
                              setFilter(
                                "status",
                                e.target.value as typeof filters.status,
                              )
                            }
                          >
                            {STATUS_OPTIONS.map((opt) => (
                              <option
                                key={opt.value || "all"}
                                value={opt.value}
                              >
                                {opt.label}
                              </option>
                            ))}
                          </select>
                        </th>
                        <th className="px-3 pb-2 pt-1">
                          <select
                            aria-label="Filter task type"
                            className={filterInputClass}
                            value={filters.task_type}
                            onChange={(e) =>
                              setFilter("task_type", e.target.value)
                            }
                          >
                            <option value="">All types</option>
                            {taskTypeOptions.map((t) => (
                              <option key={t} value={t}>
                                {t}
                              </option>
                            ))}
                          </select>
                        </th>
                        <th className="px-3 pb-2 pt-1">
                          <input
                            type="text"
                            placeholder="Filter…"
                            aria-label="Filter name"
                            className={filterInputClass}
                            value={filters.name}
                            onChange={(e) => setFilter("name", e.target.value)}
                          />
                        </th>
                        {showNamespaceColumn && (
                          <th className="px-3 pb-2 pt-1">
                            <select
                              aria-label="Filter namespace"
                              className={filterInputClass}
                              value={filters.namespace}
                              onChange={(e) =>
                                setFilter("namespace", e.target.value)
                              }
                            >
                              <option value="">All namespaces</option>
                              <option value="__none__">(none)</option>
                              {namespaceOptions.map((ns) => (
                                <option key={ns} value={ns}>
                                  {ns}
                                </option>
                              ))}
                            </select>
                          </th>
                        )}
                        <th className="px-3 pb-2 pt-1">
                          <input
                            type="text"
                            placeholder="Filter…"
                            aria-label="Filter id"
                            className={filterInputClass}
                            value={filters.id}
                            onChange={(e) => setFilter("id", e.target.value)}
                          />
                        </th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-200 bg-surface-elevated dark:divide-gray-800 dark:bg-gray-900">
                      {data.items.length === 0 && (
                        <tr>
                          <td
                            colSpan={showNamespaceColumn ? 6 : 5}
                            className="px-4 py-8 text-center text-sm text-gray-500"
                          >
                            No tasks match the current filters
                          </td>
                        </tr>
                      )}
                      {data.items.map((task) => (
                        <tr
                          key={task.id}
                          className="cursor-pointer hover:bg-slate-100 dark:hover:bg-gray-800/50"
                          onClick={() => setSelected(task)}
                        >
                          <td className="px-3 py-2.5 font-mono text-xs text-gray-600 dark:text-gray-400 whitespace-nowrap">
                            {formatTaskDateTime(task.enqueued_at)}
                          </td>
                          <td className="px-3 py-2.5">
                            <Badge variant={statusVariant(task.status)}>
                              {task.status}
                            </Badge>
                          </td>
                          <td className="px-3 py-2.5 text-sm text-gray-800 dark:text-gray-200">
                            {task.task_type}
                          </td>
                          <td className="px-3 py-2.5 text-sm text-gray-800 dark:text-gray-200">
                            {task.display_name || "—"}
                          </td>
                          {showNamespaceColumn && (
                            <td className="px-3 py-2.5 text-sm text-gray-600 dark:text-gray-400">
                              {task.namespace || "—"}
                            </td>
                          )}
                          <td className="px-3 py-2.5 font-mono text-[11px] text-gray-500 break-all">
                            {task.id}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <div className="mt-3 flex flex-wrap items-center justify-between gap-2 text-sm text-gray-500">
                  <span>
                    {data.total} task{data.total === 1 ? "" : "s"}
                    {data.total > PAGE_SIZE &&
                      ` · page ${data.page} of ${totalPages}`}
                  </span>
                  <div className="flex items-center gap-1">
                    <Button
                      variant="ghost"
                      size="sm"
                      disabled={page <= 1}
                      onClick={() => setPage((p) => Math.max(1, p - 1))}
                    >
                      <ChevronLeft className="h-4 w-4" />
                      Previous
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      disabled={page >= totalPages}
                      onClick={() => setPage((p) => p + 1)}
                    >
                      Next
                      <ChevronRight className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              </>
            )}
          </QueryAccessGate>

          {selected && (
            <TaskDetailModal
              taskId={selected.id}
              summary={selected}
              onClose={() => setSelected(null)}
              onCanceled={() =>
                void qc.invalidateQueries({ queryKey: ["tasks"] })
              }
              onRetried={() =>
                void qc.invalidateQueries({ queryKey: ["tasks"] })
              }
            />
          )}
        </div>
      </div>
    </div>
  );
}
