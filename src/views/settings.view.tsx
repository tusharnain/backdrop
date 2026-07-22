import { useEffect, useState } from "react";
import { useSettingsStore } from "@/stores/settings.store";
import type { Settings, Theme } from "@/types";

export function SettingsView() {
  const { settings, fetchSettings, update } = useSettingsStore();
  const [draft, setDraft] = useState<Settings | null>(null);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    fetchSettings();
  }, [fetchSettings]);

  useEffect(() => {
    if (settings && !draft) setDraft(settings);
  }, [settings, draft]);

  if (!draft) return null;

  const handleSave = async () => {
    await update(draft);
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  };

  return (
    <div className="max-w-lg space-y-8">
      <div>
        <h1 className="text-2xl font-semibold text-foreground">Settings</h1>
        <p className="text-sm text-muted-foreground">App preferences.</p>
      </div>

      <Section title="General">
        <Row
          label="Launch at startup"
          description="Start Backdrop automatically when you log in."
        >
          <Toggle
            checked={draft.launchAtStartup}
            onChange={(v) => setDraft((d) => d && { ...d, launchAtStartup: v })}
          />
        </Row>

        <Row
          label="Show notifications"
          description="Notify when a new wallpaper is applied."
        >
          <Toggle
            checked={draft.showNotifications}
            onChange={(v) => setDraft((d) => d && { ...d, showNotifications: v })}
          />
        </Row>
      </Section>

      <Section title="Appearance">
        <Row label="Theme" description="Controls the app window color scheme.">
          <select
            value={draft.theme}
            onChange={(e) =>
              setDraft((d) => d && { ...d, theme: e.target.value as Theme })
            }
            className="rounded-md border border-border bg-background px-2 py-1 text-sm text-foreground focus:outline-none focus:ring-1 focus:ring-ring"
          >
            <option value="system">System</option>
            <option value="light">Light</option>
            <option value="dark">Dark</option>
          </select>
        </Row>
      </Section>

      <Section title="Cache">
        <Row
          label="Max cache size"
          description="Maximum disk space used for downloaded wallpapers."
        >
          <div className="flex items-center gap-2">
            <input
              type="number"
              min={50}
              max={5000}
              step={50}
              value={draft.maxCacheMb}
              onChange={(e) =>
                setDraft((d) => d && { ...d, maxCacheMb: Number(e.target.value) })
              }
              className="w-20 rounded-md border border-border bg-background px-2 py-1 text-sm text-foreground focus:outline-none focus:ring-1 focus:ring-ring"
            />
            <span className="text-sm text-muted-foreground">MB</span>
          </div>
        </Row>
      </Section>

      <button
        onClick={handleSave}
        className="rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground transition-opacity hover:opacity-90"
      >
        {saved ? "Saved!" : "Save Settings"}
      </button>
    </div>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="space-y-4">
      <h2 className="text-xs font-semibold uppercase tracking-widest text-muted-foreground">
        {title}
      </h2>
      <div className="divide-y divide-border rounded-lg border border-border">
        {children}
      </div>
    </div>
  );
}

function Row({
  label,
  description,
  children,
}: {
  label: string;
  description: string;
  children: React.ReactNode;
}) {
  return (
    <div className="flex items-center justify-between px-4 py-3">
      <div>
        <p className="text-sm font-medium text-foreground">{label}</p>
        <p className="text-xs text-muted-foreground">{description}</p>
      </div>
      {children}
    </div>
  );
}

function Toggle({
  checked,
  onChange,
}: {
  checked: boolean;
  onChange: (value: boolean) => void;
}) {
  return (
    <button
      role="switch"
      aria-checked={checked}
      onClick={() => onChange(!checked)}
      className={`relative h-5 w-9 rounded-full transition-colors ${
        checked ? "bg-primary" : "bg-muted"
      }`}
    >
      <div
        className={`absolute top-0.5 h-4 w-4 rounded-full bg-white shadow transition-transform ${
          checked ? "translate-x-4" : "translate-x-0.5"
        }`}
      />
    </button>
  );
}
