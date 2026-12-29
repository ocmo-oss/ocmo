import { useQuery } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { Plus } from "lucide-react";
import { namespacesApi } from "../api/namespaces";
import { transformatorsApi } from "../api/transformators";
import { QueryAccessGate } from "../components/QueryAccessGate";
import { PermissionDenied } from "../components/items/PermissionDenied";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Skeleton } from "../components/ui/Skeleton";
import { useTransformatorPermissions } from "../hooks/useTransformatorPermissions";
import { formatUserDateTimeRelative } from "../lib/datetime";

const COLUMNS = ["Name", "Type", "Description", "Updated by", "Updated"];
const DENIED = "You do not have permission to view transformators.";
const PAGE_SIZE = 50;

const loading = (
  <div className="space-y-2 p-4">
    {Array.from({ length: 6 }).map((_, i) => (
      <Skeleton key={i} className="h-10 w-full" />
    ))}
  </div>
);

export function TransformatorsPage() {
  const { namespace } = useParams<{ namespace: string }>();
  const navigate = useNavigate();
  const permissions = useTransformatorPermissions(namespace);
  const [offset, setOffset] = useState(0);
  const { data: nsMeta, isLoading: nsMetaLoading } = useQuery({
    queryKey: ["namespace", namespace],
    queryFn: ({ signal }) => namespacesApi.get(namespace!, signal),
    enabled: !!namespace,
    staleTime: 60_000,
  });
  const featureEnabled = Boolean(nsMeta?.transformators_enabled);

  useEffect(() => {
    setOffset(0);
  }, [namespace]);

  const { data, isLoading, isError, error } = useQuery({
    queryKey: ["transformators", namespace, offset],
    queryFn: ({ signal }) =>
      transformatorsApi.list(namespace!, { limit: PAGE_SIZE, offset }, signal),
    enabled: !!namespace && featureEnabled,
    staleTime: 15_000,
  });

  if (nsMetaLoading || !permissions.isReady) return loading;
  if (!featureEnabled) {
    return (
      <div className="flex h-full items-center justify-center p-6">
        <p className="text-sm text-gray-500">
          Transformators are not enabled for this namespace.{" "}
          <Link
            to={`/ns/${namespace}/settings`}
            className="text-brand-600 hover:underline"
          >
            Enable them in namespace settings
          </Link>
          .
        </p>
      </div>
    );
  }
  // Name-restricted policies grant no area-wide read but still list items.
  if (
    !permissions.canRead &&
    !permissions.canWrite &&
    data &&
    data.count === 0
  ) {
    return <PermissionDenied message={DENIED} />;
  }

  return (
    <div className="flex h-full w-full min-w-0 flex-col">
      <div className="flex shrink-0 items-center justify-between border-b px-6 py-4 dark:border-gray-700">
        <h1 className="text-base font-semibold text-gray-900 dark:text-gray-100">
          Transformators —{" "}
          <span className="font-mono text-brand-600">{namespace}</span>
        </h1>
        {permissions.canWrite && (
          <Button
            variant="primary"
            size="sm"
            onClick={() => navigate(`/ns/${namespace}/transformators/~new`)}
          >
            <Plus className="h-4 w-4" /> New transformator
          </Button>
        )}
      </div>

      <QueryAccessGate
        isLoading={isLoading}
        isError={isError}
        error={error}
        hasData={!!data}
        permissionDeniedMessage={DENIED}
        loadingFallback={loading}
      >
        <div className="flex min-h-0 flex-1 flex-col">
          <div className="min-h-0 flex-1 overflow-auto">
            {data && (
              <table className="w-full table-fixed divide-y divide-slate-200 dark:divide-gray-800">
                <thead className="sticky top-0 z-10 bg-surface dark:bg-gray-800/50">
                  <tr>
                    {COLUMNS.map((column) => (
                      <th
                        key={column}
                        className="px-4 py-2.5 text-left text-xs font-medium uppercase tracking-wide text-gray-500"
                      >
                        {column}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200 bg-surface-elevated dark:divide-gray-800/50 dark:bg-gray-900">
                  {data.transformators.map((item) => (
                    <tr
                      key={item.name}
                      className="cursor-pointer hover:bg-slate-100 dark:hover:bg-gray-800/40"
                      onClick={() =>
                        navigate(`/ns/${namespace}/transformators/${item.name}`)
                      }
                    >
                      <td className="truncate px-4 py-2.5 text-sm font-medium text-gray-800 dark:text-gray-200">
                        <span className="inline-flex min-w-0 max-w-full items-baseline gap-2">
                          <Link
                            to={`/ns/${namespace}/transformators/${item.name}`}
                            className="truncate font-mono"
                            onClick={(e) => e.stopPropagation()}
                          >
                            {item.name}
                          </Link>
                          <span
                            className="shrink-0 text-xs font-normal text-gray-400"
                            title="Revision"
                          >
                            revision {item.revision}
                          </span>
                        </span>
                      </td>
                      <td className="px-4 py-2.5">
                        <Badge
                          variant={item.type === "global" ? "warning" : "info"}
                        >
                          {item.type}
                        </Badge>
                      </td>
                      <td className="truncate px-4 py-2.5 text-sm text-gray-600 dark:text-gray-400">
                        {item.description || "—"}
                      </td>
                      <td className="truncate px-4 py-2.5 font-mono text-xs text-gray-700 dark:text-gray-300">
                        {item.updated_by || "—"}
                      </td>
                      <td className="truncate px-4 py-2.5 text-xs text-gray-400">
                        {formatUserDateTimeRelative(item.updated_at)}
                      </td>
                    </tr>
                  ))}
                  {data.transformators.length === 0 && (
                    <tr>
                      <td
                        colSpan={COLUMNS.length}
                        className="px-4 py-12 text-center text-sm text-gray-400"
                      >
                        No transformators
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            )}
          </div>

          {data && data.count > 0 && (
            <div className="flex shrink-0 items-center justify-between border-t px-4 py-2 text-xs text-gray-500 dark:border-gray-700">
              <span>
                {data.count} transformator{data.count === 1 ? "" : "s"}
                {data.count > PAGE_SIZE && (
                  <>
                    {" "}
                    · {offset + 1}–{Math.min(offset + PAGE_SIZE, data.count)}
                  </>
                )}
              </span>
              {data.count > PAGE_SIZE && (
                <div className="flex gap-2">
                  <Button
                    size="sm"
                    variant="ghost"
                    disabled={offset === 0}
                    onClick={() => setOffset(Math.max(0, offset - PAGE_SIZE))}
                  >
                    Previous
                  </Button>
                  <Button
                    size="sm"
                    variant="ghost"
                    disabled={offset + PAGE_SIZE >= data.count}
                    onClick={() => setOffset(offset + PAGE_SIZE)}
                  >
                    Next
                  </Button>
                </div>
              )}
            </div>
          )}
        </div>
      </QueryAccessGate>
    </div>
  );
}
