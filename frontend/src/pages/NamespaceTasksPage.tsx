import { useParams } from "react-router-dom";
import { TasksPage } from "./TasksPage";
import { useNamespacePermissions } from "../hooks/useNamespacePermissions";
import { PermissionDenied } from "../components/items/PermissionDenied";
import { Skeleton } from "../components/ui/Skeleton";

export function NamespaceTasksPage() {
  const { namespace } = useParams<{ namespace: string }>();
  const nsPermissions = useNamespacePermissions(namespace);

  if (!namespace) return null;

  if (nsPermissions.isLoading) {
    return (
      <div className="flex h-full min-h-0 w-full flex-col">
        <div className="min-h-0 flex-1 overflow-y-auto">
          <div className="mx-auto max-w-6xl px-6 py-8">
            <Skeleton className="h-8 w-56" />
          </div>
        </div>
      </div>
    );
  }

  if (!nsPermissions.canWrite) {
    return (
      <PermissionDenied message="You do not have permission to view background tasks for this namespace." />
    );
  }

  return <TasksPage scopedNamespace={namespace} />;
}
