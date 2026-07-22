import { useEffect } from "react";
import { useWallpaperStore } from "@/stores/wallpaper.store";

export function useCurrentWallpaper() {
  const { current, isLoading, fetchCurrent, nextWallpaper, toggleFavorite } =
    useWallpaperStore();

  useEffect(() => {
    fetchCurrent();
  }, [fetchCurrent]);

  return { current, isLoading, nextWallpaper, toggleFavorite };
}
