import { Plus } from "lucide-react";
import { useState } from "react";
import { SourceRow } from "@/components/features/source-row";
import { useSourcesStore } from "@/stores/sources.store";
import type { SourceKind } from "@/types";
import { SOURCE_LABELS } from "@/types";

export function SourcesView() {
  const { sources, addLocal, addOnline, remove, toggle } = useSourcesStore();
  const [adding, setAdding] = useState<SourceKind | "local" | null>(null);
  const [form, setForm] = useState<Record<string, string>>({});

  const handleAdd = async () => {
    if (!adding) return;
    const name = form.name ?? SOURCE_LABELS[adding as SourceKind];

    if (adding === "local") {
      await addLocal(name, form.path ?? "");
    } else {
      const { name: _n, ...rest } = form;
      await addOnline(adding as SourceKind, name, rest);
    }
    setAdding(null);
    setForm({});
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-foreground">Sources</h1>
          <p className="text-sm text-muted-foreground">
            Where Backdrop fetches wallpapers from.
          </p>
        </div>
        <div className="relative">
          <button
            onClick={() => setAdding(adding ? null : "local")}
            className="flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground hover:opacity-90"
          >
            <Plus className="h-4 w-4" />
            Add Source
          </button>
        </div>
      </div>

      {/* Add form */}
      {adding && (
        <div className="rounded-lg border border-border bg-card p-4 space-y-3">
          <div className="flex gap-2">
            {(["local", "bing", "nasa_apod", "unsplash", "reddit", "wikimedia"] as const).map(
              (k) => (
                <button
                  key={k}
                  onClick={() => setAdding(k)}
                  className={`rounded px-2 py-1 text-xs font-medium transition-colors ${
                    adding === k
                      ? "bg-primary text-primary-foreground"
                      : "bg-muted text-muted-foreground hover:bg-accent"
                  }`}
                >
                  {SOURCE_LABELS[k]}
                </button>
              )
            )}
          </div>

          <input
            type="text"
            placeholder="Source name"
            value={form.name ?? ""}
            onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))}
            className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring"
          />

          {adding === "local" && (
            <input
              type="text"
              placeholder="Folder path, e.g. /home/user/Wallpapers"
              value={form.path ?? ""}
              onChange={(e) => setForm((f) => ({ ...f, path: e.target.value }))}
              className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring"
            />
          )}

          {adding === "reddit" && (
            <input
              type="text"
              placeholder="Subreddit name, e.g. EarthPorn"
              value={form.subreddit ?? ""}
              onChange={(e) => setForm((f) => ({ ...f, subreddit: e.target.value }))}
              className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring"
            />
          )}

          {adding === "unsplash" && (
            <>
              <input
                type="text"
                placeholder="Search query, e.g. nature"
                value={form.query ?? ""}
                onChange={(e) => setForm((f) => ({ ...f, query: e.target.value }))}
                className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring"
              />
              <input
                type="text"
                placeholder="Unsplash Access Key"
                value={form.access_key ?? ""}
                onChange={(e) =>
                  setForm((f) => ({ ...f, access_key: e.target.value }))
                }
                className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring"
              />
            </>
          )}

          {adding === "nasa_apod" && (
            <input
              type="text"
              placeholder="NASA API key (optional — uses DEMO_KEY)"
              value={form.api_key ?? ""}
              onChange={(e) => setForm((f) => ({ ...f, api_key: e.target.value }))}
              className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring"
            />
          )}

          <div className="flex gap-2">
            <button
              onClick={handleAdd}
              className="rounded-md bg-primary px-3 py-1.5 text-sm font-medium text-primary-foreground hover:opacity-90"
            >
              Add
            </button>
            <button
              onClick={() => { setAdding(null); setForm({}); }}
              className="rounded-md border border-border px-3 py-1.5 text-sm text-muted-foreground hover:bg-accent"
            >
              Cancel
            </button>
          </div>
        </div>
      )}

      <div className="space-y-2">
        {sources.length === 0 ? (
          <p className="py-8 text-center text-sm text-muted-foreground">
            No sources yet. Add a folder or an online source.
          </p>
        ) : (
          sources.map((s) => (
            <SourceRow key={s.id} source={s} onToggle={toggle} onRemove={remove} />
          ))
        )}
      </div>
    </div>
  );
}
