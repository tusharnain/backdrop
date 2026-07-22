export interface Wallpaper {
  id: string;
  path: string;
  sourceId: string;
  title: string | null;
  description: string | null;
  author: string | null;
  sourceUrl: string | null;
  isFavorite: boolean;
  appliedAt: string; // ISO 8601
}
