import {
  Clock,
  Cog,
  Image,
  LayoutDashboard,
  ListVideo,
} from "lucide-react";
import { cn } from "@/lib/utils";
import type { AppView } from "@/App";

interface NavItem {
  id: AppView;
  label: string;
  icon: React.ElementType;
}

const NAV_ITEMS: NavItem[] = [
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { id: "sources", label: "Sources", icon: Image },
  { id: "schedule", label: "Schedule", icon: Clock },
  { id: "history", label: "History", icon: ListVideo },
  { id: "settings", label: "Settings", icon: Cog },
];

interface SidebarProps {
  current: AppView;
  onNavigate: (view: AppView) => void;
}

export function Sidebar({ current, onNavigate }: SidebarProps) {
  return (
    <aside className="flex w-56 flex-col border-r border-border bg-card">
      <div className="flex-1 space-y-0.5 px-2 py-4">
        {NAV_ITEMS.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            onClick={() => onNavigate(id)}
            className={cn(
              "flex w-full items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors",
              current === id
                ? "bg-primary/10 text-primary"
                : "text-muted-foreground hover:bg-accent hover:text-accent-foreground"
            )}
          >
            <Icon className="h-4 w-4 shrink-0" />
            {label}
          </button>
        ))}
      </div>

      <div className="border-t border-border px-4 py-3">
        <p className="text-[10px] text-muted-foreground/50">Backdrop v0.1.0</p>
      </div>
    </aside>
  );
}
