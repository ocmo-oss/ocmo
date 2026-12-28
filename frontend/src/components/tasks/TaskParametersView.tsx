import { Fragment, type ReactNode } from "react";
import { cn } from "../ui/cn";

function tryParseJsonString(value: string): unknown {
  const trimmed = value.trim();
  if (!trimmed.startsWith("{") && !trimmed.startsWith("[")) {
    return value;
  }
  try {
    return JSON.parse(trimmed) as unknown;
  } catch {
    return value;
  }
}

/** Normalize API parameters: parse JSON in string fields (e.g. webhook body). */
export function normalizeTaskParameters(params: unknown): unknown {
  if (params === null || params === undefined) {
    return params;
  }
  if (typeof params === "string") {
    return tryParseJsonString(params);
  }
  if (Array.isArray(params)) {
    return params.map((item) =>
      typeof item === "string" ? tryParseJsonString(item) : item,
    );
  }
  if (typeof params === "object") {
    const out: Record<string, unknown> = {};
    for (const [key, raw] of Object.entries(params)) {
      if (
        typeof raw === "string" &&
        (key === "body" || key.endsWith("_json"))
      ) {
        out[key] = tryParseJsonString(raw);
      } else if (raw !== null && typeof raw === "object") {
        out[key] = normalizeTaskParameters(raw);
      } else if (typeof raw === "string") {
        out[key] = tryParseJsonString(raw);
      } else {
        out[key] = raw;
      }
    }
    return out;
  }
  return params;
}

function isPlainObject(value: unknown): value is Record<string, unknown> {
  return value !== null && typeof value === "object" && !Array.isArray(value);
}

function formatLeaf(value: unknown): string {
  if (value === null || value === undefined) return "—";
  if (typeof value === "boolean") return value ? "true" : "false";
  if (typeof value === "number") return String(value);
  if (typeof value === "string") return value;
  return JSON.stringify(value);
}

function LeafValue({ value }: { value: unknown }) {
  const text = formatLeaf(value);
  const long = text.length > 80 || text.includes("\n");

  if (long) {
    return (
      <pre
        className="max-h-20 overflow-auto whitespace-pre-wrap break-all font-mono text-[11px] leading-snug text-gray-800 dark:text-gray-200"
        title={text.length > 200 ? text : undefined}
      >
        {text}
      </pre>
    );
  }

  return (
    <span
      className="break-all font-mono text-[11px] leading-snug text-gray-800 dark:text-gray-200"
      title={text}
    >
      {text}
    </span>
  );
}

function labelCellClass(depth: number): string {
  return cn(
    "w-[7rem] max-w-[7rem] shrink-0 py-px pr-2 align-top text-[11px] leading-snug text-gray-500 dark:text-gray-400",
    depth > 0 && "border-l border-slate-200 pl-2 dark:border-gray-600",
  );
}

function ParameterRows({
  fields,
  depth,
}: {
  fields: Record<string, unknown>;
  depth: number;
}) {
  return (
    <>
      {Object.entries(fields).map(([key, val]) => {
        if (isPlainObject(val)) {
          return (
            <Fragment key={key}>
              <tr className="border-t border-slate-200/60 first:border-t-0 dark:border-gray-700/60">
                <td
                  colSpan={2}
                  className={cn(
                    "py-0.5 text-[11px] font-medium text-gray-600 dark:text-gray-300",
                    depth > 0 &&
                      "border-l border-slate-200 pl-2 dark:border-gray-600",
                  )}
                >
                  {key}
                </td>
              </tr>
              <ParameterRows fields={val} depth={depth + 1} />
            </Fragment>
          );
        }

        if (Array.isArray(val)) {
          const compact =
            val.length > 0 &&
            val.every(
              (item) =>
                item === null ||
                ["string", "number", "boolean"].includes(typeof item),
            );
          return (
            <tr
              key={key}
              className="border-t border-slate-200/60 first:border-t-0 dark:border-gray-700/60"
            >
              <td className={labelCellClass(depth)}>{key}</td>
              <td className="min-w-0 py-px align-top">
                {compact ? (
                  <LeafValue value={val.map((x) => formatLeaf(x)).join(", ")} />
                ) : (
                  <pre className="max-h-20 overflow-auto whitespace-pre-wrap break-all font-mono text-[11px] leading-snug text-gray-800 dark:text-gray-200">
                    {JSON.stringify(val, null, 2)}
                  </pre>
                )}
              </td>
            </tr>
          );
        }

        return (
          <tr
            key={key}
            className="border-t border-slate-200/60 first:border-t-0 dark:border-gray-700/60"
          >
            <td className={labelCellClass(depth)}>{key}</td>
            <td className="min-w-0 py-px align-top">
              <LeafValue value={val} />
            </td>
          </tr>
        );
      })}
    </>
  );
}

function ParametersShell({ children }: { children: ReactNode }) {
  return (
    <div
      className={cn(
        "max-h-[min(13rem,32vh)] overflow-auto rounded border border-slate-200/80 px-2 py-1",
        "dark:border-gray-700/80",
      )}
    >
      {children}
    </div>
  );
}

export function TaskParametersView({ parameters }: { parameters: unknown }) {
  const normalized = normalizeTaskParameters(parameters);

  if (normalized === null || normalized === undefined) {
    return <span className="text-xs text-gray-500">—</span>;
  }

  if (!isPlainObject(normalized)) {
    return (
      <ParametersShell>
        <LeafValue value={normalized} />
      </ParametersShell>
    );
  }

  return (
    <ParametersShell>
      <table className="w-full table-fixed border-collapse">
        <tbody>
          <ParameterRows fields={normalized} depth={0} />
        </tbody>
      </table>
    </ParametersShell>
  );
}
