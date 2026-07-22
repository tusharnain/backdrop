import type { Wallpaper } from "@/types";
import { WallpaperCard } from "./wallpaper-card";

interface ThumbnailGridProps {
  wallpapers: Wallpaper[];
  onToggleFavorite?: (id: string, value: boolean) => void;
}

export function ThumbnailGrid({ wallpapers, onToggleFavorite }: ThumbnailGridProps) {
  if (wallpapers.length === 0) {
    return (
      <p className="py-12 text-center text-sm text-muted-foreground">
        No wallpapers yet.
      </p>
    );
  }

  return (
    <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
      {wallpapers.map((w) => (
        <WallpaperCard
          key={w.id}
          wallpaper={w}
          onToggleFavorite={onToggleFavorite}
        />
      ))}
    </div>
  );
}
