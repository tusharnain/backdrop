import { create } from "zustand";
import type { Settings } from "@/types";
import { BackdropApi } from "@/lib/api";

interface SettingsState {
  settings: Settings | null;

  fetchSettings: () => Promise<void>;
  update: (settings: Settings) => Promise<void>;
}

export const useSettingsStore = create<SettingsState>((set) => ({
  settings: null,

  fetchSettings: async () => {
    const settings = await BackdropApi.getSettings();
    set({ settings });
  },

  update: async (settings) => {
    const updated = await BackdropApi.updateSettings(settings);
    set({ settings: updated });
  },
}));
