import { useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import MonacoEditor, { type OnMount } from "@monaco-editor/react";
import { Field, Label, Switch } from "@headlessui/react";
import * as monaco from "monaco-editor";
import {
  AlertTriangle,
  ArrowLeft,
  FlaskConical,
  Save,
  Trash2,
} from "lucide-react";
import { ApiError } from "../api/client";
import { namespacesApi } from "../api/namespaces";
import { transformatorsApi } from "../api/transformators";
import type {
  Transformator,
  TransformatorPayload,
  TransformatorType,
} from "../api/types";
import { QueryAccessGate } from "../components/QueryAccessGate";
import { TransformatorTestModal } from "../components/TransformatorTestModal";
import { Button } from "../components/ui/Button";
import { cn } from "../components/ui/cn";
import { Input } from "../components/ui/Input";
import { Modal } from "../components/ui/Modal";
import { Skeleton } from "../components/ui/Skeleton";
import { useDebouncedValue } from "../hooks/useDebouncedValue";
import { useMonacoEditorTheme } from "../hooks/useMonacoEditorTheme";
import { useTransformatorPermissions } from "../hooks/useTransformatorPermissions";
import {
  parseCodeProblems,
  TRANSFORMATOR_HEADER,
  TRANSFORMATOR_NAME_PATTERN,
  TRANSFORMATOR_STUB,
  type CodeProblem,
} from "../lib/transformator";
import { useDirtyGuard } from "../lib/useDirtyGuard";
import { pushApiError } from "../store/notifications";

const NEW_ROUTE = "~new";
const DENIED = "You do not have permission to view this transformator.";

export function TransformatorEditorPage() {
  const { namespace, name } = useParams<{ namespace: string; name: string }>();
  const isNew = name === NEW_ROUTE;
  const { data: nsMeta, isLoading: nsMetaLoading } = useQuery({
    queryKey: ["namespace", namespace],
    queryFn: ({ signal }) => namespacesApi.get(namespace!, signal),
    enabled: !!namespace,
    staleTime: 60_000,
  });
  const featureEnabled = Boolean(nsMeta?.transformators_enabled);

  const { data, isLoading, isError, error } = useQuery({
    queryKey: ["transformator", namespace, name],
    queryFn: ({ signal }) => transformatorsApi.get(namespace!, name!, signal),
    enabled: !isNew && featureEnabled,
    retry: false,
  });

  if (nsMetaLoading) {
    return <Skeleton className="m-6 h-64 w-full" />;
  }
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

  if (isNew) return <TransformatorForm key={NEW_ROUTE} />;

  return (
    <QueryAccessGate
      isLoading={isLoading}
      isError={isError}
      error={error}
      hasData={!!data}
      permissionDeniedMessage={DENIED}
      loadingFallback={<Skeleton className="m-6 h-64 w-full" />}
    >
      {data && <TransformatorForm key={data.name} saved={data} />}
    </QueryAccessGate>
  );
}

function TransformatorForm({ saved }: { saved?: Transformator }) {
  const { namespace } = useParams<{ namespace: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const theme = useMonacoEditorTheme();
  const editorRef = useRef<monaco.editor.IStandaloneCodeEditor | null>(null);

  const [name, setName] = useState(saved?.name ?? "");
  const [type, setType] = useState<TransformatorType>(saved?.type ?? "simple");
  const [description, setDescription] = useState(saved?.description ?? "");
  const [code, setCode] = useState(saved?.code ?? TRANSFORMATOR_STUB);
  const [problems, setProblems] = useState<CodeProblem[]>([]);
  const [confirm, setConfirm] = useState<"save" | "delete" | null>(null);
  const [testing, setTesting] = useState(false);

  const nameValid = TRANSFORMATOR_NAME_PATTERN.test(name);
  const probedName = useDebouncedValue(nameValid ? name : "", 300);
  const permissions = useTransformatorPermissions(namespace, probedName);
  const readOnly = !!saved && !permissions.canWrite;

  const dirty = saved
    ? type !== saved.type ||
      description !== saved.description ||
      code !== saved.code
    : name !== "" || description !== "" || code !== TRANSFORMATOR_STUB;
  const { allowNavigationOnce } = useDirtyGuard(dirty && !readOnly);

  useEffect(() => {
    const model = editorRef.current?.getModel();
    if (!model) return;
    monaco.editor.setModelMarkers(
      model,
      "transformator",
      problems
        .filter((problem) => problem.line !== null)
        .map((problem) => {
          const line = Math.min(problem.line!, model.getLineCount());
          return {
            severity: monaco.MarkerSeverity.Error,
            message: problem.message,
            startLineNumber: line,
            endLineNumber: line,
            startColumn: 1,
            endColumn: model.getLineMaxColumn(line),
          };
        }),
    );
  }, [problems]);

  const onMount: OnMount = (editor) => {
    editorRef.current = editor;
  };

  const save = useMutation({
    mutationFn: (payload: TransformatorPayload) =>
      saved
        ? transformatorsApi.replace(namespace!, saved.name, payload)
        : transformatorsApi.create(namespace!, name, payload),
    onSuccess: (item) => {
      setProblems([]);
      queryClient.setQueryData(["transformator", namespace, item.name], item);
      void queryClient.invalidateQueries({
        queryKey: ["transformators", namespace],
      });
      if (!saved) {
        allowNavigationOnce();
        navigate(`/ns/${namespace}/transformators/${item.name}`, {
          replace: true,
        });
      }
    },
    onError: (e: Error) => {
      if (e instanceof ApiError && e.status === 422) {
        setProblems(parseCodeProblems(e.detail));
        return;
      }
      pushApiError("Failed to save transformator", e);
    },
  });

  const remove = useMutation({
    mutationFn: () => transformatorsApi.delete(namespace!, saved!.name),
    onSuccess: () => {
      void queryClient.invalidateQueries({
        queryKey: ["transformators", namespace],
      });
      queryClient.removeQueries({
        queryKey: ["transformator", namespace, saved!.name],
      });
      allowNavigationOnce();
      navigate(`/ns/${namespace}/transformators`);
    },
    onError: (e: Error) => pushApiError("Failed to delete transformator", e),
  });

  const submit = () => save.mutate({ type, description, code });
  // Global code reaches every config in the namespace as soon as it is saved.
  const onSave = () => (type === "global" ? setConfirm("save") : submit());

  return (
    <div className="flex h-full w-full min-w-0 flex-col">
      <div className="flex items-center justify-between gap-3 border-b px-6 py-4 dark:border-gray-700">
        <div className="flex min-w-0 items-center gap-3">
          <Button
            variant="ghost"
            size="sm"
            aria-label="Back to transformators"
            onClick={() => navigate(`/ns/${namespace}/transformators`)}
          >
            <ArrowLeft className="h-4 w-4" />
          </Button>
          <h1 className="truncate text-base font-semibold text-gray-900 dark:text-gray-100">
            {saved ? saved.name : "New transformator"}
          </h1>
          {saved && (
            <span className="text-xs text-gray-500">
              revision {saved.revision}
            </span>
          )}
          {readOnly && <span className="text-xs text-gray-500">read only</span>}
        </div>
        <div className="flex gap-2">
          {saved && permissions.canDelete && (
            <Button
              variant="outline-danger"
              size="sm"
              onClick={() => setConfirm("delete")}
              loading={remove.isPending}
            >
              <Trash2 className="h-4 w-4" /> Delete
            </Button>
          )}
          {!readOnly && (
            <Button
              size="sm"
              onClick={() => setTesting(true)}
              disabled={!nameValid || !permissions.canWrite}
            >
              <FlaskConical className="h-4 w-4" /> Test
            </Button>
          )}
          {!readOnly && (
            <Button
              variant="primary"
              size="sm"
              onClick={onSave}
              loading={save.isPending}
              disabled={
                !nameValid || !dirty || (!saved && !permissions.canWrite)
              }
            >
              <Save className="h-4 w-4" /> {saved ? "Save" : "Create"}
            </Button>
          )}
        </div>
      </div>

      <div className="grid gap-3 px-6 py-4 md:grid-cols-[minmax(0,1fr)_minmax(0,2fr)]">
        <Input
          label="Name"
          value={name}
          disabled={!!saved}
          placeholder="fix-encoding"
          onChange={(e) => setName(e.target.value)}
          error={
            name && !nameValid
              ? "Letters, digits, - and _; starts with a letter or digit"
              : undefined
          }
        />
        <Input
          label="Description"
          value={description}
          disabled={readOnly}
          onChange={(e) => setDescription(e.target.value)}
        />
      </div>

      <div className="flex min-h-[3.5rem] items-center gap-4 px-6 pb-3">
        <Field className="flex shrink-0 items-center gap-2">
          <Label className="text-sm font-medium text-gray-700 dark:text-gray-300">
            Global
          </Label>
          <Switch
            checked={type === "global"}
            disabled={readOnly}
            onChange={(checked) => setType(checked ? "global" : "simple")}
            className={cn(
              "relative inline-flex h-5 w-9 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-brand-500 disabled:cursor-not-allowed disabled:opacity-50",
              type === "global"
                ? "bg-brand-600"
                : "bg-slate-300 dark:bg-gray-700",
            )}
          >
            <span
              aria-hidden="true"
              className={cn(
                "pointer-events-none inline-block h-4 w-4 rounded-full bg-white shadow transition",
                type === "global" ? "translate-x-4" : "translate-x-0",
              )}
            />
          </Switch>
        </Field>
        {type === "global" ? (
          <div
            role="status"
            className="flex min-w-0 flex-1 gap-2 rounded-md border border-yellow-500/50 bg-yellow-100 px-3 py-2 text-xs text-yellow-900 dark:bg-yellow-900/30 dark:text-yellow-300"
          >
            <AlertTriangle className="h-4 w-4 shrink-0" />
            <span>
              A global transformator affects the resolution of every config in
              namespace "{namespace}". Be careful: any mistake in the code might
              block resolution.
              {!saved && (
                <span className="mt-1 block">
                  Tip: create it as simple first, test it on a config that lists
                  it, and only then switch it to global.
                </span>
              )}
            </span>
          </div>
        ) : (
          <p className="text-xs text-gray-500">
            Runs only for configs that list it in _ocmo.transformators.
          </p>
        )}
      </div>

      <div
        className="border-y bg-surface px-6 py-1.5 font-mono text-[13px] text-gray-500 dark:border-gray-700 dark:bg-gray-800/50"
        aria-label="Function header"
      >
        {TRANSFORMATOR_HEADER}
      </div>
      <div className="min-h-[16rem] flex-1 pl-6">
        <MonacoEditor
          language="python"
          theme={theme}
          value={code}
          onMount={onMount}
          onChange={(value) => {
            setCode(value ?? "");
            setProblems([]);
          }}
          options={{
            readOnly,
            minimap: { enabled: false },
            fontSize: 13,
            scrollBeyondLastLine: false,
            tabSize: 4,
            insertSpaces: true,
            fixedOverflowWidgets: true,
          }}
        />
      </div>

      {problems.length > 0 && (
        <ul
          role="alert"
          className="max-h-32 overflow-auto border-t px-6 py-2 text-xs text-red-600 dark:border-gray-700 dark:text-red-400"
        >
          {problems.map((problem, index) => (
            <li key={index}>
              {problem.line !== null && `Line ${problem.line}: `}
              {problem.message}
            </li>
          ))}
        </ul>
      )}

      <TransformatorTestModal
        open={testing}
        onClose={() => setTesting(false)}
        namespace={namespace!}
        name={name}
        code={code}
      />

      <Modal
        open={confirm !== null}
        onClose={() => setConfirm(null)}
        title={
          confirm === "delete"
            ? "Delete transformator"
            : "Save global transformator"
        }
        footer={
          <>
            <Button size="sm" onClick={() => setConfirm(null)}>
              Cancel
            </Button>
            <Button
              size="sm"
              variant={confirm === "delete" ? "danger" : "primary"}
              onClick={() => {
                if (confirm === "delete") remove.mutate();
                else submit();
                setConfirm(null);
              }}
            >
              {confirm === "delete" ? "Delete" : "Save"}
            </Button>
          </>
        }
      >
        <p className="text-sm text-gray-600 dark:text-gray-400">
          {confirm === "delete"
            ? "Configs that still list it will stop resolving."
            : `It will run on every config resolved in namespace "${namespace}", starting immediately.`}
        </p>
      </Modal>
    </div>
  );
}
