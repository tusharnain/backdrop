import { create } from "zustand";
import type { Source, SourceKind } from "@/types";
import { BackdropApi } from "@/lib/api";

interface SourcesState {
  sources: Source[];
  isLoading: boolean;

  fetchSources: () => Promise<void>;
  addLocal: (name: string, path: string) => Promise<void>;
  addOnline: (kind: SourceKind, name: string, config: Record<string, unknown>) => Promise<void>;
  remove: (id: string) => Promise<void>;
  toggle: (id: string, enabled: boolean) => Promise<void>;
}

export const useSourcesStore = create<SourcesState>((set) => ({
  sources: [],
  isLoading: false,

  fetchSources: async () => {
    set({ isLoading: true });
    try {
      const sources = await BackdropApi.getSources();
      set({ sources });
    } finally {
      set({ isLoading: false });
    }
  },

  addLocal: async (name, path) => {
    const source = await BackdropApi.addLocalSource(name, path);
    set((s) => ({ sources: [...s.sources, source] }));
  },

  addOnline: async (kind, name, config) => {
    const source = await BackdropApi.addOnlineSource(kind, name, config);
    set((s) => ({ sources: [...s.sources, source] }));
  },

  remove: async (id) => {
    await BackdropApi.removeSource(id);
    set((s) => ({ sources: s.sources.filter((src) => src.id !== id) }));
  },

  toggle: async (id, enabled) => {
    await BackdropApi.toggleSource(id, enabled);
    set((s) => ({
      sources: s.sources.map((src) =>
        src.id === id ? { ...src, enabled } : src
      ),
    }));
  },
}));
