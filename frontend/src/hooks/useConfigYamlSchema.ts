import { useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  fetchConfigDataSchema,
  fetchConfigMetadataSchema,
} from "../api/schema";
import { namespacesApi } from "../api/namespaces";
import { transformatorsApi } from "../api/transformators";
import { permissionsConfigPath } from "../lib/builtinPaths";
import {
  buildConfigEditorSchema,
  configEditorModelPath,
  omitOcmoProperties,
  withTransformatorNames,
} from "../lib/configEditorSchema";
import { isJsonSchemaConfigContent } from "../lib/ocmoMetadata";
import { PERMISSIONS_POLICY_CONFIG_PATH } from "../lib/permissionSchema";
import { useConfigMetadataKey } from "../store/health";

interface UseConfigYamlSchemaOptions {
  namespace: string;
  path: string;
  versionRef?: string;
  /** Live editor buffer; used to detect metadata `is_json_schema` before save. */
  editorContent?: string;
  /** When false, only metadata-key autocomplete is available (unsaved new configs). */
  hasSavedVersion?: boolean;
}

export function useConfigYamlSchema({
  namespace,
  path,
  versionRef,
  editorContent = "",
  hasSavedVersion = true,
}: UseConfigYamlSchemaOptions) {
  const configMetadataKey = useConfigMetadataKey();
  const modelPath = configEditorModelPath(namespace, path);
  const permissionsPolicyPath = permissionsConfigPath();
  const isPermissionsPolicyConfig =
    path === permissionsPolicyPath || path === PERMISSIONS_POLICY_CONFIG_PATH;

  const metadataQuery = useQuery({
    queryKey: ["config-metadata-schema"],
    queryFn: ({ signal }) => fetchConfigMetadataSchema(signal),
    staleTime: Number.POSITIVE_INFINITY,
  });

  const isJsonSchemaMode = useMemo(
    () => isJsonSchemaConfigContent(editorContent, configMetadataKey),
    [editorContent, configMetadataKey],
  );

  const dataSchemaQuery = useQuery({
    queryKey: ["config-data-schema", namespace, path, versionRef ?? "latest"],
    queryFn: ({ signal }) =>
      fetchConfigDataSchema(
        namespace,
        path,
        versionRef ? { version: versionRef } : undefined,
        signal,
      ),
    enabled:
      hasSavedVersion && (!isJsonSchemaMode || isPermissionsPolicyConfig),
  });

  const namespaceQuery = useQuery({
    queryKey: ["namespace", namespace],
    queryFn: ({ signal }) => namespacesApi.get(namespace, signal),
    staleTime: 60_000,
  });
  const transformatorsFeatureEnabled = Boolean(
    namespaceQuery.data?.transformators_enabled,
  );

  // Only readable names are offered; a config may list any name.
  const transformatorsQuery = useQuery({
    queryKey: ["transformators", namespace],
    queryFn: ({ signal }) =>
      transformatorsApi.list(namespace, { limit: 500 }, signal),
    enabled: transformatorsFeatureEnabled,
    staleTime: 30_000,
    retry: false,
  });

  const composedSchema = useMemo(() => {
    if (!metadataQuery.data || !configMetadataKey) {
      return null;
    }
    const useExplicitDataSchema =
      isPermissionsPolicyConfig && Boolean(dataSchemaQuery.data);
    let ocmoSchema = metadataQuery.data;
    if (!transformatorsFeatureEnabled) {
      ocmoSchema = omitOcmoProperties(ocmoSchema, ["transformators"]);
    } else {
      ocmoSchema = withTransformatorNames(
        ocmoSchema,
        (transformatorsQuery.data?.transformators ?? [])
          .filter((item) => item.type === "simple")
          .map((item) => item.name),
      );
    }
    return buildConfigEditorSchema(
      configMetadataKey,
      ocmoSchema,
      dataSchemaQuery.data ?? null,
      {
        isJsonSchemaMode: isJsonSchemaMode && !useExplicitDataSchema,
        useExplicitDataSchema,
      },
    );
  }, [
    configMetadataKey,
    metadataQuery.data,
    transformatorsFeatureEnabled,
    transformatorsQuery.data,
    dataSchemaQuery.data,
    isJsonSchemaMode,
    isPermissionsPolicyConfig,
  ]);

  return {
    modelPath,
    composedSchema,
    metadataKey: configMetadataKey,
    isJsonSchemaMode,
    isReady: Boolean(composedSchema),
  };
}
