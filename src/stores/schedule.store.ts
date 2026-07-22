import { create } from "zustand";
import type { Schedule } from "@/types";
import { BackdropApi } from "@/lib/api";

interface ScheduleState {
  schedule: Schedule | null;
  isPaused: boolean;

  fetchSchedule: () => Promise<void>;
  update: (schedule: Schedule) => Promise<void>;
  pause: () => Promise<void>;
  resume: () => Promise<void>;
}

export const useScheduleStore = create<ScheduleState>((set) => ({
  schedule: null,
  isPaused: false,

  fetchSchedule: async () => {
    const schedule = await BackdropApi.getSchedule();
    set({ schedule });
  },

  update: async (schedule) => {
    const updated = await BackdropApi.updateSchedule(schedule);
    set({ schedule: updated });
  },

  pause: async () => {
    await BackdropApi.pauseScheduler();
    set({ isPaused: true });
  },

  resume: async () => {
    await BackdropApi.resumeScheduler();
    set({ isPaused: false });
  },
}));
