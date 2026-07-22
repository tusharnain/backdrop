import { useEffect, useState } from "react";
import { useScheduleStore } from "@/stores/schedule.store";
import type { Schedule } from "@/types";
import { formatMinutes } from "@/lib/formatters";

const INTERVALS = [5, 10, 15, 30, 60, 120, 240, 480, 1440];

export function ScheduleView() {
  const { schedule, isPaused, fetchSchedule, update, pause, resume } =
    useScheduleStore();
  const [draft, setDraft] = useState<Schedule | null>(null);

  useEffect(() => {
    fetchSchedule();
  }, [fetchSchedule]);

  useEffect(() => {
    if (schedule && !draft) setDraft(schedule);
  }, [schedule, draft]);

  if (!draft) return null;

  const handleSave = () => update(draft);

  const field = <K extends keyof Schedule>(key: K) => ({
    checked: draft[key] as boolean,
    onChange: (e: React.ChangeEvent<HTMLInputElement>) =>
      setDraft((d) => d && { ...d, [key]: e.target.checked }),
  });

  return (
    <div className="max-w-lg space-y-8">
      <div>
        <h1 className="text-2xl font-semibold text-foreground">Schedule</h1>
        <p className="text-sm text-muted-foreground">
          Control when and how wallpapers rotate.
        </p>
      </div>

      <Section title="Rotation">
        <Toggle label="Auto-rotate" {...field("enabled")} />

        <div className="space-y-1.5">
          <label className="text-sm font-medium text-foreground">
            Interval
          </label>
          <div className="flex flex-wrap gap-2">
            {INTERVALS.map((m) => (
              <button
                key={m}
                onClick={() => setDraft((d) => d && { ...d, intervalMinutes: m })}
                className={`rounded-md px-3 py-1 text-sm transition-colors ${
                  draft.intervalMinutes === m
                    ? "bg-primary text-primary-foreground"
                    : "bg-muted text-muted-foreground hover:bg-accent"
                }`}
              >
                {formatMinutes(m)}
              </button>
            ))}
          </div>
        </div>

        <Toggle label="Shuffle" {...field("shuffle")} />
      </Section>

      <Section title="Power">
        <Toggle label="Pause on battery" {...field("pauseOnBattery")} />
        <Toggle label="Pause when fullscreen" {...field("pauseOnFullscreen")} />
      </Section>

      <div className="flex gap-3">
        <button
          onClick={handleSave}
          className="rounded-lg bg-primary px-4 py-2 text-sm font-medium text-primary-foreground hover:opacity-90"
        >
          Save
        </button>
        <button
          onClick={isPaused ? resume : pause}
          className="rounded-lg border border-border px-4 py-2 text-sm font-medium text-muted-foreground hover:bg-accent"
        >
          {isPaused ? "Resume" : "Pause"}
        </button>
      </div>
    </div>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="space-y-4">
      <h2 className="text-xs font-semibold uppercase tracking-widest text-muted-foreground">
        {title}
      </h2>
      <div className="space-y-4">{children}</div>
    </div>
  );
}

function Toggle({
  label,
  checked,
  onChange,
}: {
  label: string;
  checked: boolean;
  onChange: (e: React.ChangeEvent<HTMLInputElement>) => void;
}) {
  return (
    <label className="flex cursor-pointer items-center justify-between">
      <span className="text-sm text-foreground">{label}</span>
      <input type="checkbox" checked={checked} onChange={onChange} className="sr-only" />
      <div
        className={`relative h-5 w-9 rounded-full transition-colors ${
          checked ? "bg-primary" : "bg-muted"
        }`}
      >
        <div
          className={`absolute top-0.5 h-4 w-4 rounded-full bg-white shadow transition-transform ${
            checked ? "translate-x-4" : "translate-x-0.5"
          }`}
        />
      </div>
    </label>
  );
}
