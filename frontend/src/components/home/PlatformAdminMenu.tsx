import { useCallback, useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  ChevronDown,
  ClipboardList,
  Globe,
  ListTodo,
  Shield,
} from "lucide-react";
import { Button } from "../ui/Button";
import { cn } from "../ui/cn";

const LINKS = [
  {
    label: "Audit log",
    description: "Cross-namespace activity",
    icon: ClipboardList,
    to: "/audit",
  },
  {
    label: "Permissions",
    description: "Global access rules",
    icon: Shield,
    to: "/permissions/global",
  },
  {
    label: "Background tasks",
    description: "Workers and webhooks",
    icon: ListTodo,
    to: "/tasks",
  },
] as const;

/** Cross-namespace admin routes; keeps the namespaces home header compact. */
export function PlatformAdminMenu() {
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const rootRef = useRef<HTMLDivElement>(null);

  const close = useCallback(() => setOpen(false), []);

  useEffect(() => {
    if (!open) return;
    const onPointerDown = (event: MouseEvent) => {
      if (!rootRef.current?.contains(event.target as Node)) close();
    };
    const onKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") close();
    };
    document.addEventListener("mousedown", onPointerDown);
    window.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("mousedown", onPointerDown);
      window.removeEventListener("keydown", onKey);
    };
  }, [open, close]);

  return (
    <div ref={rootRef} className="relative">
      <Button
        type="button"
        variant="ghost"
        size="sm"
        className="whitespace-nowrap"
        aria-expanded={open}
        aria-haspopup="menu"
        onClick={() => setOpen((value) => !value)}
      >
        <Globe className="h-4 w-4 shrink-0" aria-hidden />
        Platform
        <ChevronDown
          className={cn(
            "h-3.5 w-3.5 shrink-0 opacity-70",
            open && "rotate-180",
          )}
          aria-hidden
        />
      </Button>
      {open && (
        <div
          role="menu"
          className="absolute right-0 z-20 mt-1 w-60 rounded-md border border-slate-200 bg-surface-elevated py-1 shadow-lg dark:border-gray-700 dark:bg-gray-900"
        >
          {LINKS.map(({ label, description, icon: Icon, to }) => (
            <button
              key={to}
              type="button"
              role="menuitem"
              className="flex w-full gap-3 px-3 py-2 text-left text-sm hover:bg-slate-100 dark:hover:bg-gray-800"
              onClick={() => {
                close();
                navigate(to);
              }}
            >
              <Icon
                className="mt-0.5 h-4 w-4 shrink-0 text-gray-500"
                aria-hidden
              />
              <span>
                <span className="block font-medium text-gray-900 dark:text-gray-100">
                  {label}
                </span>
                <span className="block text-xs text-gray-500">
                  {description}
                </span>
              </span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
