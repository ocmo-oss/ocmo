import { useEffect, useMemo, useRef, useState } from "react";
import { ChevronDown, Search } from "lucide-react";
import { cn } from "./cn";

export interface SearchableSelectOption {
  value: string;
  label: string;
}

interface SearchableSelectProps {
  value: string;
  onChange: (value: string) => void;
  options: SearchableSelectOption[];
  className?: string;
  triggerClassName?: string;
  searchPlaceholder?: string;
  ariaLabel?: string;
}

export function SearchableSelect({
  value,
  onChange,
  options,
  className,
  triggerClassName,
  searchPlaceholder = "Search…",
  ariaLabel,
}: SearchableSelectProps) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [highlighted, setHighlighted] = useState(0);
  const listRef = useRef<HTMLDivElement>(null);

  const selectedLabel =
    options.find((option) => option.value === value)?.label ??
    (value === "" ? "any" : value);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return options;
    return options.filter(
      (option) =>
        option.label.toLowerCase().includes(q) ||
        option.value.toLowerCase().includes(q),
    );
  }, [options, query]);

  useEffect(() => {
    if (!open) {
      setQuery("");
      setHighlighted(0);
    }
  }, [open]);

  useEffect(() => {
    setHighlighted(0);
  }, [query, filtered.length]);

  const pick = (next: string) => {
    onChange(next);
    setOpen(false);
  };

  const onSearchKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "ArrowDown") {
      e.preventDefault();
      setHighlighted((i) => Math.min(i + 1, Math.max(filtered.length - 1, 0)));
    } else if (e.key === "ArrowUp") {
      e.preventDefault();
      setHighlighted((i) => Math.max(i - 1, 0));
    } else if (e.key === "Enter" && filtered[highlighted]) {
      e.preventDefault();
      pick(filtered[highlighted]!.value);
    } else if (e.key === "Escape") {
      setOpen(false);
    }
  };

  return (
    <div className={cn("relative", className)}>
      <button
        type="button"
        aria-label={ariaLabel}
        aria-expanded={open}
        onClick={(e) => {
          e.stopPropagation();
          setOpen((o) => !o);
        }}
        className={cn(
          "m-0 w-full cursor-pointer text-left font-sans hover:border-brand-400",
          "border-slate-400 bg-surface-elevated text-gray-800",
          "dark:border-gray-600 dark:bg-gray-800 dark:text-gray-200",
          "focus:border-brand-500 focus:outline-none focus:ring-1 focus:ring-brand-500",
          triggerClassName ??
            "flex items-center justify-between gap-1 rounded border px-1.5 py-0.5 text-[11px] leading-tight shadow-sm",
        )}
      >
        <span className="truncate">{selectedLabel}</span>
        <ChevronDown className="h-3 w-3 shrink-0 opacity-60" />
      </button>

      {open && (
        <>
          <div
            className="fixed inset-0 z-40"
            aria-hidden
            onClick={(e) => {
              e.stopPropagation();
              setOpen(false);
            }}
          />
          <div
            className="absolute left-0 top-full z-50 mt-0.5 min-w-[max(100%,11rem)] rounded-md border border-slate-300 bg-surface-elevated shadow-lg dark:border-gray-600 dark:bg-gray-900"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="border-b border-slate-200 p-1.5 dark:border-gray-700">
              <div className="flex h-6 items-center gap-1.5 rounded border border-slate-300 bg-surface px-1.5 focus-within:border-brand-500 focus-within:ring-1 focus-within:ring-brand-500 dark:border-gray-600 dark:bg-gray-800">
                <Search
                  className="h-3 w-3 shrink-0 text-gray-400"
                  aria-hidden
                />
                <input
                  type="text"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  onKeyDown={onSearchKeyDown}
                  placeholder={searchPlaceholder}
                  className="min-w-0 flex-1 border-0 bg-transparent p-0 text-[11px] leading-none text-gray-800 placeholder:text-gray-400 focus:outline-none focus:ring-0 dark:text-gray-200"
                  autoFocus
                />
              </div>
            </div>
            <div
              ref={listRef}
              className="max-h-48 overflow-y-auto py-0.5"
              role="listbox"
            >
              {filtered.length === 0 && (
                <p className="px-2 py-1.5 text-[11px] text-gray-400">
                  No matches
                </p>
              )}
              {filtered.map((option, index) => (
                <button
                  key={option.value || "__empty__"}
                  type="button"
                  role="option"
                  aria-selected={option.value === value}
                  onMouseEnter={() => setHighlighted(index)}
                  onClick={() => pick(option.value)}
                  className={cn(
                    "flex w-full px-2 py-1 text-left text-[11px] hover:bg-slate-100 dark:hover:bg-gray-800",
                    option.value === value &&
                      "bg-brand-50 dark:bg-brand-900/20",
                    highlighted === index && "bg-slate-100 dark:bg-gray-800",
                  )}
                >
                  {option.label}
                </button>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  );
}
