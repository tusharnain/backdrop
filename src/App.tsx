import { useState } from "react";
import { AppShell } from "@/components/layout/app-shell";
import { useDaemonState } from "@/hooks/use-daemon-state";
import { DashboardView } from "@/views/dashboard.view";
import { HistoryView } from "@/views/history.view";
import { ScheduleView } from "@/views/schedule.view";
import { SettingsView } from "@/views/settings.view";
import { SourcesView } from "@/views/sources.view";

export type AppView = "dashboard" | "sources" | "schedule" | "history" | "settings";

export default function App() {
  const [view, setView] = useState<AppView>("dashboard");

  useDaemonState();

  return (
    <AppShell view={view} onNavigate={setView}>
      {view === "dashboard" && <DashboardView />}
      {view === "sources" && <SourcesView />}
      {view === "schedule" && <ScheduleView />}
      {view === "history" && <HistoryView />}
      {view === "settings" && <SettingsView />}
    </AppShell>
  );
}
