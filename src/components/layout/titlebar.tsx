import { getCurrentWindow } from "@tauri-apps/api/window";
import { Minus, Square, X } from "lucide-react";
import { cn } from "@/lib/utils";

export function Titlebar() {
  const win = getCurrentWindow();

  return (
    <div className="app-region-drag flex h-9 items-center justify-between border-b border-border bg-background px-3 select-none">
      <div className="flex items-center gap-2">
        <div className="h-3 w-3 rounded-full bg-primary/60" />
        <span className="text-xs font-medium text-muted-foreground">Backdrop</span>
      </div>

      <div className="no-drag flex items-center">
        <WinBtn onClick={() => win.minimize()} label="Minimize">
          <Minus className="h-3 w-3" />
        </WinBtn>
        <WinBtn onClick={() => win.toggleMaximize()} label="Maximize">
          <Square className="h-3 w-3" />
        </WinBtn>
        <WinBtn
          onClick={() => win.close()}
          label="Close"
          className="hover:bg-destructive hover:text-destructive-foreground"
        >
          <X className="h-3 w-3" />
        </WinBtn>
      </div>
    </div>
  );
}

function WinBtn({
  children,
  onClick,
  label,
  className,
}: {
  children: React.ReactNode;
  onClick: () => void;
  label: string;
  className?: string;
}) {
  return (
    <button
      onClick={onClick}
      aria-label={label}
      className={cn(
        "flex h-9 w-9 items-center justify-center text-muted-foreground",
        "transition-colors hover:bg-accent hover:text-accent-foreground",
        className
      )}
    >
      {children}
    </button>
  );
}
