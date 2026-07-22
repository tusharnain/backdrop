import { Loader2, RefreshCw, Shuffle } from "lucide-react";
import { useCurrentWallpaper } from "@/hooks/use-current-wallpaper";
import { basename } from "@/lib/formatters";
import { cn } from "@/lib/utils";

export function DashboardView() {
  const { current, isLoading, nextWallpaper, toggleFavorite } =
    useCurrentWallpaper();

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold text-foreground">Dashboard</h1>
        <p className="text-sm text-muted-foreground">
          Your current wallpaper and quick controls.
        </p>
      </div>

      {/* Current wallpaper preview */}
      <div className="overflow-hidden rounded-xl border border-border bg-card">
        {current ? (
          <>
            <div className="aspect-video w-full overflow-hidden bg-muted">
              <img
                src={`asset://localhost/${current.path}`}
                alt={current.title ?? basename(current.path)}
                className="h-full w-full object-cover"
                onError={(e) => {
                  (e.target as HTMLImageElement).style.opacity = "0.3";
                }}
              />
            </div>
            <div className="flex items-start justify-between p-4">
              <div className="min-w-0">
                <p className="truncate font-medium text-foreground">
                  {current.title ?? basename(current.path)}
                </p>
                {current.author && (
                  <p className="text-sm text-muted-foreground">
                    by {current.author}
                  </p>
                )}
                {current.description && (
                  <p className="mt-1 line-clamp-2 text-xs text-muted-foreground/70">
                    {current.description}
                  </p>
                )}
              </div>
            </div>
          </>
        ) : (
          <div className="flex aspect-video items-center justify-center bg-muted text-muted-foreground">
            <p className="text-sm">No wallpaper set yet</p>
          </div>
        )}
      </div>

      {/* Controls */}
      <div className="flex gap-3">
        <button
          onClick={nextWallpaper}
          disabled={isLoading}
          className={cn(
            "flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground",
            "transition-opacity hover:opacity-90 disabled:opacity-50"
          )}
        >
          {isLoading ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : (
            <Shuffle className="h-4 w-4" />
          )}
          Next Wallpaper
        </button>

        {current && (
          <button
            onClick={() => toggleFavorite(current.id, !current.isFavorite)}
            className={cn(
              "flex items-center gap-2 rounded-lg border border-border px-4 py-2 text-sm font-medium",
              "transition-colors hover:bg-accent",
              current.isFavorite && "border-rose-500/40 text-rose-400"
            )}
          >
            {current.isFavorite ? "Unfavorite" : "Favorite"}
          </button>
        )}
      </div>
    </div>
  );
}
