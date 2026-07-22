export type Theme = "system" | "light" | "dark";

export interface Settings {
  launchAtStartup: boolean;
  showNotifications: boolean;
  maxCacheMb: number;
  theme: Theme;
}
