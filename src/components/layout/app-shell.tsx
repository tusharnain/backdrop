import type { AppView } from "@/App";
import { Sidebar } from "./sidebar";
import { Titlebar } from "./titlebar";

interface AppShellProps {
  view: AppView;
  onNavigate: (view: AppView) => void;
  children: React.ReactNode;
}

export function AppShell({ view, onNavigate, children }: AppShellProps) {
  return (
    <div className="flex h-screen flex-col overflow-hidden">
      <Titlebar />
      <div className="flex flex-1 overflow-hidden">
        <Sidebar current={view} onNavigate={onNavigate} />
        <main className="flex-1 overflow-y-auto bg-background p-6">
          {children}
        </main>
      </div>
    </div>
  );
}
