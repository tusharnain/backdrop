export type SourceKind =
  | "local"
  | "bing"
  | "nasa_apod"
  | "unsplash"
  | "reddit"
  | "wikimedia";

export interface Source {
  id: string;
  kind: SourceKind;
  name: string;
  enabled: boolean;
  config: Record<string, unknown>;
}

export const SOURCE_LABELS: Record<SourceKind, string> = {
  local: "Local Folder",
  bing: "Bing Daily",
  nasa_apod: "NASA APOD",
  unsplash: "Unsplash",
  reddit: "Reddit",
  wikimedia: "Wikimedia POTD",
};
