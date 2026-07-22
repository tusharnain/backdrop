import { useEffect } from "react";
import { useScheduleStore } from "@/stores/schedule.store";
import { useSettingsStore } from "@/stores/settings.store";
import { useSourcesStore } from "@/stores/sources.store";
import { useWallpaperStore } from "@/stores/wallpaper.store";

/** Bootstraps all global state on app mount. */
export function useDaemonState() {
  const fetchCurrent = useWallpaperStore((s) => s.fetchCurrent);
  const fetchHistory = useWallpaperStore((s) => s.fetchHistory);
  const fetchSources = useSourcesStore((s) => s.fetchSources);
  const fetchSchedule = useScheduleStore((s) => s.fetchSchedule);
  const fetchSettings = useSettingsStore((s) => s.fetchSettings);

  useEffect(() => {
    void fetchCurrent();
    void fetchHistory();
    void fetchSources();
    void fetchSchedule();
    void fetchSettings();
  }, [fetchCurrent, fetchHistory, fetchSources, fetchSchedule, fetchSettings]);
}
