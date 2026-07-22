import { ExternalLink, Heart } from "lucide-react";
import type { Wallpaper } from "@/types";
import { basename, formatRelativeDate } from "@/lib/formatters";
import { cn } from "@/lib/utils";

interface WallpaperCardProps {
  wallpaper: Wallpaper;
  onToggleFavorite?: (id: string, value: boolean) => void;
  className?: string;
}

export function WallpaperCard({
  wallpaper,
  onToggleFavorite,
  className,
}: WallpaperCardProps) {
  const displayName =
    wallpaper.title ?? basename(wallpaper.path);

  return (
    <div
      className={cn(
        "group relative overflow-hidden rounded-lg border border-border bg-card",
        className
      )}
    >
      <div className="aspect-video w-full overflow-hidden bg-muted">
        <img
          src={`asset://localhost/${wallpaper.path}`}
          alt={displayName}
          className="h-full w-full object-cover transition-transform group-hover:scale-105"
          loading="lazy"
          onError={(e) => {
            (e.target as HTMLImageElement).style.display = "none";
          }}
        />
      </div>

      <div className="p-3">
        <p className="truncate text-sm font-medium text-foreground">
          {displayName}
        </p>
        {wallpaper.author && (
          <p className="truncate text-xs text-muted-foreground">
            by {wallpaper.author}
          </p>
        )}
        <p className="mt-1 text-xs text-muted-foreground/60">
          {formatRelativeDate(wallpaper.appliedAt)}
        </p>
      </div>

      <div className="absolute right-2 top-2 flex gap-1 opacity-0 transition-opacity group-hover:opacity-100">
        {wallpaper.sourceUrl && (
          <a
            href={wallpaper.sourceUrl}
            target="_blank"
            rel="noreferrer"
            className="rounded bg-black/60 p-1 text-white hover:bg-black/80"
            aria-label="Open source"
          >
            <ExternalLink className="h-3 w-3" />
          </a>
        )}
        {onToggleFavorite && (
          <button
            onClick={() => onToggleFavorite(wallpaper.id, !wallpaper.isFavorite)}
            className={cn(
              "rounded bg-black/60 p-1 hover:bg-black/80",
              wallpaper.isFavorite ? "text-rose-400" : "text-white"
            )}
            aria-label={wallpaper.isFavorite ? "Unfavorite" : "Favorite"}
          >
            <Heart
              className="h-3 w-3"
              fill={wallpaper.isFavorite ? "currentColor" : "none"}
            />
          </button>
        )}
      </div>
    </div>
  );
}
