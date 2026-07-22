import { create } from "zustand";
import type { Wallpaper } from "@/types";
import { BackdropApi } from "@/lib/api";

interface WallpaperState {
  current: Wallpaper | null;
  history: Wallpaper[];
  isLoading: boolean;

  fetchCurrent: () => Promise<void>;
  fetchHistory: () => Promise<void>;
  nextWallpaper: () => Promise<void>;
  toggleFavorite: (id: string, value: boolean) => Promise<void>;
}

export const useWallpaperStore = create<WallpaperState>((set, get) => ({
  current: null,
  history: [],
  isLoading: false,

  fetchCurrent: async () => {
    const current = await BackdropApi.getCurrentWallpaper();
    set({ current });
  },

  fetchHistory: async () => {
    const history = await BackdropApi.getHistory(200);
    set({ history });
  },

  nextWallpaper: async () => {
    set({ isLoading: true });
    try {
      const wallpaper = await BackdropApi.nextWallpaper();
      set((s) => ({
        current: wallpaper,
        history: [wallpaper, ...s.history],
      }));
    } finally {
      set({ isLoading: false });
    }
  },

  toggleFavorite: async (id, value) => {
    await BackdropApi.toggleFavorite(id, value);
    set((s) => ({
      history: s.history.map((w) =>
        w.id === id ? { ...w, isFavorite: value } : w
      ),
      current:
        s.current?.id === id
          ? { ...s.current, isFavorite: value }
          : s.current,
    }));
  },
}));
