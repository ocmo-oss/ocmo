import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import MonacoEditor from "@monaco-editor/react";
import { Play } from "lucide-react";
import { ApiError } from "../api/client";
import { transformatorsApi } from "../api/transformators";
import { useMonacoEditorTheme } from "../hooks/useMonacoEditorTheme";
import {
  TRANSFORMATOR_TEST_CONFIG,
  TRANSFORMATOR_TEST_CONTEXT,
} from "../lib/transformator";
import { Button } from "./ui/Button";
import { Modal } from "./ui/Modal";

interface Props {
  open: boolean;
  onClose: () => void;
  namespace: string;
  name: string;
  code: string;
}

const PANE =
  "max-h-48 overflow-auto whitespace-pre-wrap break-words rounded-md border bg-surface px-3 py-2 font-mono text-xs dark:border-gray-700 dark:bg-gray-800/50";
const HEADING = "text-sm font-medium text-gray-700 dark:text-gray-300";

/** Runs the unsaved code on dummy data; the data lives as long as the editor. */
export function TransformatorTestModal({
  open,
  onClose,
  namespace,
  name,
  code,
}: Props) {
  const theme = useMonacoEditorTheme();
  const [config, setConfig] = useState(TRANSFORMATOR_TEST_CONFIG);
  const [context, setContext] = useState(TRANSFORMATOR_TEST_CONTEXT);

  const run = useMutation({
    mutationFn: () =>
      transformatorsApi.test(namespace, name, { code, config, context }),
  });
  const result = run.data;

  const close = () => {
    run.reset();
    onClose();
  };

  return (
    <Modal
      open={open}
      onClose={close}
      title="Test transformator"
      size="2xl"
      footer={
        <>
          <Button size="sm" onClick={close}>
            Close
          </Button>
          <Button
            size="sm"
            variant="primary"
            onClick={() => run.mutate()}
            loading={run.isPending}
          >
            <Play className="h-4 w-4" /> Run
          </Button>
        </>
      }
    >
      <p className="mb-3 text-xs text-gray-500">
        Runs the code as it is in the editor, on this data only. Nothing is
        saved.
      </p>
      <div className="grid gap-3 md:grid-cols-2">
        {[
          { label: "Config", value: config, onChange: setConfig },
          { label: "Context", value: context, onChange: setContext },
        ].map((editor) => (
          <div key={editor.label} className="min-w-0">
            <h3 className={HEADING}>{editor.label}</h3>
            <div className="mt-1 h-48 rounded-md border dark:border-gray-700">
              <MonacoEditor
                language="yaml"
                theme={theme}
                value={editor.value}
                onChange={(value) => editor.onChange(value ?? "")}
                options={{
                  minimap: { enabled: false },
                  fontSize: 12,
                  lineNumbers: "off",
                  scrollBeyondLastLine: false,
                  tabSize: 2,
                  fixedOverflowWidgets: true,
                  ariaLabel: editor.label,
                }}
              />
            </div>
          </div>
        ))}
      </div>

      {run.isError && (
        <pre
          role="alert"
          className="mt-4 whitespace-pre-wrap break-words text-xs text-red-600 dark:text-red-400"
        >
          {run.error instanceof ApiError ? run.error.detail : run.error.message}
        </pre>
      )}

      {result && (
        <div className="mt-4 space-y-3">
          <section>
            <h3 className={HEADING}>{result.ok ? "Result" : "Error"}</h3>
            {result.ok ? (
              <pre
                className={`${PANE} mt-1 text-gray-900 dark:text-gray-100`}
                aria-label="Result"
              >
                {result.result}
              </pre>
            ) : (
              <pre
                role="alert"
                className={`${PANE} mt-1 text-red-600 dark:text-red-400`}
              >
                {result.line != null && `Line ${result.line}: `}
                {result.error}
              </pre>
            )}
          </section>
          <section>
            <h3 className={HEADING}>Output</h3>
            {result.output ? (
              <pre
                className={`${PANE} mt-1 text-gray-900 dark:text-gray-100`}
                aria-label="Output"
              >
                {result.output}
              </pre>
            ) : (
              <p className="mt-1 text-xs text-gray-500">Nothing printed.</p>
            )}
            {result.output_truncated && (
              <p className="mt-1 text-xs text-yellow-700 dark:text-yellow-300">
                Output was cut at 64 KiB.
              </p>
            )}
          </section>
        </div>
      )}
    </Modal>
  );
}
