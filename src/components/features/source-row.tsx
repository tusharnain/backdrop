import { Trash2 } from "lucide-react";
import type { Source } from "@/types";
import { SOURCE_LABELS } from "@/types";
import { cn } from "@/lib/utils";

interface SourceRowProps {
  source: Source;
  onToggle: (id: string, enabled: boolean) => void;
  onRemove: (id: string) => void;
}

export function SourceRow({ source, onToggle, onRemove }: SourceRowProps) {
  const label = SOURCE_LABELS[source.kind];
  const detail =
    source.kind === "local"
      ? (source.config.path as string)
      : source.kind === "reddit"
        ? `r/${source.config.subreddit as string}`
        : null;

  return (
    <div className="flex items-center gap-3 rounded-lg border border-border bg-card px-4 py-3">
      <div
        className={cn(
          "h-2 w-2 shrink-0 rounded-full",
          source.enabled ? "bg-green-500" : "bg-muted-foreground/40"
        )}
      />
      <div className="min-w-0 flex-1">
        <p className="truncate text-sm font-medium text-foreground">
          {source.name}
        </p>
        <p className="truncate text-xs text-muted-foreground">
          {label}
          {detail ? ` · ${detail}` : ""}
        </p>
      </div>

      <label className="relative inline-flex cursor-pointer items-center">
        <input
          type="checkbox"
          checked={source.enabled}
          onChange={(e) => onToggle(source.id, e.target.checked)}
          className="peer sr-only"
        />
        <div className="peer h-5 w-9 rounded-full bg-muted after:absolute after:left-[2px] after:top-[2px] after:h-4 after:w-4 after:rounded-full after:bg-white after:transition-all peer-checked:bg-primary peer-checked:after:translate-x-full" />
      </label>

      <button
        onClick={() => onRemove(source.id)}
        className="rounded p-1 text-muted-foreground hover:bg-destructive/10 hover:text-destructive"
        aria-label="Remove source"
      >
        <Trash2 className="h-4 w-4" />
      </button>
    </div>
  );
}
