import { useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import { authApi } from "../api/auth";
import { transformatorPermissionOps } from "../lib/permissionSchema";
import { usePermissionActions } from "./usePermissionActions";

/** Permissions on one transformator, or on the area as a whole when *name* is empty. */
export function useTransformatorPermissions(
  namespace: string | undefined,
  name = "",
) {
  const queryEnabled = !!namespace;
  const { actions } = usePermissionActions(namespace, queryEnabled);
  const operations = useMemo(
    () => transformatorPermissionOps(actions),
    [actions],
  );

  const { data, isFetched } = useQuery({
    queryKey: ["can-i", "transformators", namespace, name, operations],
    queryFn: ({ signal }) =>
      authApi.canI(
        { namespace: namespace!, resource: name, operations },
        signal,
      ),
    enabled: queryEnabled && operations.length > 0,
    staleTime: 30_000,
  });

  const allowed = isFetched ? (data?.allowed ?? {}) : {};

  return {
    isReady: isFetched,
    canRead: allowed["transformator:read"] ?? false,
    canWrite: allowed["transformator:write"] ?? false,
    canDelete: allowed["transformator:delete"] ?? false,
  };
}
