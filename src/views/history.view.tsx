import { useState } from "react";
import { ThumbnailGrid } from "@/components/features/thumbnail-grid";
import { useWallpaperStore } from "@/stores/wallpaper.store";

type Filter = "all" | "favorites";

export function HistoryView() {
  const { history, toggleFavorite } = useWallpaperStore();
  const [filter, setFilter] = useState<Filter>("all");

  const displayed =
    filter === "favorites" ? history.filter((w) => w.isFavorite) : history;

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-foreground">History</h1>
          <p className="text-sm text-muted-foreground">
            {history.length} wallpapers in history.
          </p>
        </div>

        <div className="flex rounded-md border border-border overflow-hidden">
          {(["all", "favorites"] as const).map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`px-3 py-1.5 text-sm capitalize transition-colors ${
                filter === f
                  ? "bg-primary text-primary-foreground"
                  : "text-muted-foreground hover:bg-accent"
              }`}
            >
              {f}
            </button>
          ))}
        </div>
      </div>

      <ThumbnailGrid wallpapers={displayed} onToggleFavorite={toggleFavorite} />
    </div>
  );
}
